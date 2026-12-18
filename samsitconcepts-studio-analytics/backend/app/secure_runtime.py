"""Opt-in AWS secure DEV runtime; no credentials or tokens returned/logged."""
import hashlib
import json
import os
import re
import threading
import time
from dataclasses import dataclass
from pathlib import Path

import boto3
import psycopg
from botocore.config import Config
from psycopg_pool import ConnectionPool

from app.oidc import AlbVerifier


class SecurityError(RuntimeError):
    pass


def require(ok, reason):
    if not ok:
        raise SecurityError(reason)


def parse_object(raw, fields):
    require(isinstance(raw, str) and len(raw) <= 32768, "invalid configuration")
    def unique(pairs):
        out = {}
        for key, value in pairs:
            require(key not in out, "duplicate configuration key")
            out[key] = value
        return out
    value = json.loads(raw, object_pairs_hook=unique)
    require(isinstance(value, dict) and set(value) == fields, "invalid configuration fields")
    return value


@dataclass(frozen=True)
class Settings:
    account: str
    role_arn: str
    secret_arn: str
    parameter: str
    db_host: str
    db_name: str
    db_user: str
    ca_path: str
    ca_sha256: str
    alb_arn: str
    oidc_issuer: str
    oidc_client: str
    region: str = "us-east-1"

    @classmethod
    def from_env(cls, env=os.environ):
        keys = ["SANDBOX_ACCOUNT", "WORKLOAD_ROLE_ARN", "AUTHZ_SECRET_ARN", "RUNTIME_PARAMETER",
                "EXPECTED_DB_HOST", "EXPECTED_DB_NAME", "EXPECTED_DB_USER", "RDS_CA_PATH",
                "RDS_CA_SHA256", "EXPECTED_ALB_ARN", "OIDC_ISSUER", "OIDC_CLIENT_ID"]
        require(env.get("ENVIRONMENT") == "dev" and env.get("AWS_REGION") == "us-east-1",
                "secure runtime is DEV sandbox only")
        require(all(env.get(k) for k in keys), "missing approved runtime references")
        s = cls(*(env[k] for k in keys))
        require(re.fullmatch(r"[0-9]{12}", s.account) and s.account != "000000000000", "invalid sandbox account")
        require(re.fullmatch(rf"arn:aws:iam::{s.account}:role/studio-analytics-[a-z0-9-]+-m07-api", s.role_arn),
                "invalid role reference")
        require(re.fullmatch(rf"arn:aws:secretsmanager:us-east-1:{s.account}:secret:studio-analytics/[a-z0-9-]+/dev/authz-[A-Za-z0-9]{{6}}", s.secret_arn),
                "invalid secret reference")
        require(re.fullmatch(r"/studio-analytics/[a-z0-9-]+/dev/runtime", s.parameter), "invalid parameter reference")
        require(re.fullmatch(r"[a-z0-9-]+\.cluster-[a-z0-9-]+\.us-east-1\.rds\.amazonaws\.com", s.db_host),
                "invalid Aurora cluster endpoint")
        require(re.fullmatch(r"[a-z][a-z0-9_]{0,62}", s.db_name) and s.db_user == "studio_analytics_app", "invalid DB reference")
        require(s.ca_path == "/etc/studio-rds-ca/global-bundle.pem" and re.fullmatch(r"[a-f0-9]{64}", s.ca_sha256),
                "invalid CA reference")
        require(re.fullmatch(rf"arn:aws:elasticloadbalancing:us-east-1:{s.account}:loadbalancer/app/[a-zA-Z0-9-]+/[a-f0-9]{{16}}", s.alb_arn),
                "invalid ALB ARN")
        require(s.oidc_issuer == "https://accounts.google.com" and re.fullmatch(r"[a-zA-Z0-9_.-]+\.apps\.googleusercontent\.com", s.oidc_client),
                "invalid Google OIDC references")
        return s


def pod_identity_session(settings, env=os.environ, session_factory=boto3.Session):
    for key in ("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_SESSION_TOKEN", "AWS_PROFILE",
                "AWS_DEFAULT_PROFILE", "AWS_SECURITY_TOKEN", "AWS_CONTAINER_AUTHORIZATION_TOKEN", "AWS_SHARED_CREDENTIALS_FILE", "AWS_CONFIG_FILE", "AWS_ROLE_ARN",
                "AWS_WEB_IDENTITY_TOKEN_FILE", "AWS_CONTAINER_CREDENTIALS_RELATIVE_URI", "AWS_ENDPOINT_URL"):
        require(not env.get(key), "alternative AWS credential/provider setting prohibited")
    require(not any(k.startswith("AWS_ENDPOINT_URL_") and v for k, v in env.items()), "AWS endpoint override prohibited")
    require(env.get("AWS_EC2_METADATA_DISABLED", "").lower() == "true", "disable EC2 metadata fallback")
    require(env.get("AWS_CONTAINER_CREDENTIALS_FULL_URI") == "http://169.254.170.23/v1/credentials",
            "EKS Pod Identity endpoint required")
    require(env.get("AWS_CONTAINER_AUTHORIZATION_TOKEN_FILE") ==
            "/var/run/secrets/pods.eks.amazonaws.com/serviceaccount/eks-pod-identity-token", "Pod Identity token projection required")
    session = session_factory(region_name=settings.region)
    credentials = session.get_credentials()
    require(credentials is not None and credentials.method == "container-role", "unexpected credential provider")
    return session


class TTLCache:
    def __init__(self, loader, ttl=60, clock=time.monotonic):
        self.loader, self.ttl, self.clock = loader, ttl, clock
        self.lock = threading.Lock()
        self.deadline, self.value = 0, None

    def get(self):
        with self.lock:
            now = self.clock()
            if self.value is None or now >= self.deadline:
                self.value = None  # never use stale secret/config if refresh fails
                self.value = self.loader()
                self.deadline = self.clock() + self.ttl
            return self.value


def get_allowed(client, arn):
    result = client.get_secret_value(SecretId=arn, VersionStage="AWSCURRENT")
    require(result.get("ARN") == arn, "secret ARN mismatch")
    obj = parse_object(result.get("SecretString"), {"allowed_subjects"})
    subjects = obj["allowed_subjects"]
    require(isinstance(subjects, list) and 1 <= len(subjects) <= 100 and all(
        isinstance(x, str) and re.fullmatch(r"[A-Za-z0-9_-]{1,128}", x) for x in subjects)
        and len(set(subjects)) == len(subjects), "invalid authorization policy")
    return frozenset(subjects)


def get_config(client, s):
    result = client.get_parameter(Name=s.parameter, WithDecryption=True)["Parameter"]
    require(result["Name"] == s.parameter and result["Type"] == "SecureString", "parameter mismatch")
    obj = parse_object(result["Value"], {"db_host", "db_name", "db_user", "db_port", "s3_bucket"})
    require((obj["db_host"], obj["db_name"], obj["db_user"], obj["db_port"]) ==
            (s.db_host, s.db_name, s.db_user, 5432), "database reference outside approved scope")
    require(type(obj["db_port"]) is int and (obj["s3_bucket"] is None or
            isinstance(obj["s3_bucket"], str) and re.fullmatch(r"[a-z0-9][a-z0-9.-]{1,61}[a-z0-9]", obj["s3_bucket"])),
            "invalid non-secret configuration")
    return obj


def verify_ca(settings):
    path = Path(settings.ca_path)
    require(path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == settings.ca_sha256, "RDS CA bundle hash mismatch")


def connection_kwargs(rds, conf, s):
    verify_ca(s)
    # Generate immediately before each new physical connection, never cache/log a token.
    token = rds.generate_db_auth_token(DBHostname=conf["db_host"], Port=5432, DBUsername=conf["db_user"], Region=s.region)
    require(isinstance(token, str) and bool(token), "IAM token unavailable")
    return {"host": conf["db_host"], "port": 5432, "dbname": conf["db_name"], "user": conf["db_user"],
            "password": token, "sslmode": "verify-full", "sslrootcert": s.ca_path,
            "connect_timeout": 4, "options": "-c statement_timeout=3000 -c default_transaction_read_only=on"}


class Runtime:
    def __init__(self, settings, session=None, verifier=None):
        self.settings = settings
        self.session = session if session is not None else pod_identity_session(settings)
        config = Config(connect_timeout=3, read_timeout=3, retries={"mode": "standard", "total_max_attempts": 2})
        self.sts = self.session.client("sts", config=config)
        self.sm = self.session.client("secretsmanager", config=config)
        self.ssm = self.session.client("ssm", config=config)
        self.rds = self.session.client("rds", config=config)
        self.subjects = TTLCache(lambda: get_allowed(self.sm, settings.secret_arn))
        self.conf = TTLCache(lambda: get_config(self.ssm, settings))
        self.identity = TTLCache(self._verify_role)
        self.verifier = verifier or AlbVerifier(settings.alb_arn, settings.oidc_issuer, settings.oidc_client, settings.region)
        self.pool = None
        self.lock = threading.Lock()

    def _verify_role(self):
        response = self.sts.get_caller_identity()
        role = self.settings.role_arn.rsplit("/", 1)[1]
        require(response["Account"] == self.settings.account and
                response["Arn"].startswith(f"arn:aws:sts::{self.settings.account}:assumed-role/{role}/"),
                "unexpected workload role")
        return True

    def authorize(self, token):
        sub = self.verifier.verify(token)
        self.identity.get()
        require(sub in self.subjects.get(), "subject not authorized")
        return True

    def _pool(self):
        with self.lock:
            if self.pool is None:
                runtime = self

                class IamConnection(psycopg.Connection):
                    @classmethod
                    def connect(cls, conninfo="", **kwargs):
                        # Pool calls connection class for each physical connection.
                        runtime.identity.get()
                        try:
                            return super().connect(conninfo, **connection_kwargs(runtime.rds, runtime.conf.get(), runtime.settings), **kwargs)
                        except Exception:
                            # Do not let pool log driver diagnostics including connection fields.
                            raise psycopg.OperationalError("secure database connection failed") from None

                self.pool = ConnectionPool(conninfo="", connection_class=IamConnection, min_size=0, max_size=3,
                                           timeout=5, max_lifetime=600, max_idle=60, reconnect_timeout=10,
                                           check=ConnectionPool.check_connection, open=True, name="studio-db")
            return self.pool

    def readiness(self):
        self.identity.get()
        self.subjects.get()
        self.conf.get()
        with self._pool().connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1, current_user")
                result = cur.fetchone()
                require(result == (1, self.settings.db_user), "database readiness rejected")
        return True

    def close(self):
        if self.pool is not None:
            self.pool.close()
