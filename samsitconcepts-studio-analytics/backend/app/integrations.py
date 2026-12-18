"""Bounded integration adapters; no user URLs, SQL, prompts, bucket or model IDs."""
import hashlib
import json
import os
import threading
import time
import uuid
from decimal import Decimal

import httpx
from botocore.config import Config

from app.integration_contract import validate
from app.secure_runtime import parse_object, require

PROMPT = "Synthetic photography studio: 3 orders, total USD 468. Return one short plain-text summary. No external data."
OPERATIONS = ("aurora", "s3", "bedrock", "databricks-sql", "databricks-ai")


def settings_from_env(runtime, env=os.environ):
    raw = env.get("M08_INTEGRATIONS")
    if raw is None:
        return None
    require(env.get("ENVIRONMENT") == "dev" and env.get("APP_PROFILE") == "aws-secure", "DEV secure mode required")
    config = validate(json.loads(raw), runtime.settings.account)
    db = config["databricks"]
    require(db is None or env.get("LLM_BASE_URL") == db["workspace"] + "/serving-endpoints", "Unexpected AI endpoint base")
    return config


def safe_text(value):
    require(isinstance(value, str) and 1 <= len(value.strip()) <= 4000, "Malformed AI result")
    require(not any(ord(c) < 32 and c not in "\n\t\r" for c in value), "Invalid AI result")
    return value.strip()


def s3_roundtrip(client, account, bucket):
    require(client.get_bucket_versioning(Bucket=bucket, ExpectedBucketOwner=account).get("Status") == "Enabled",
            "Versioning required")
    key = "m08/dev/synthetic/" + uuid.uuid4().hex + ".json"
    body = b'{"data_mode":"synthetic","orders":3,"revenue":468}'
    result = client.put_object(Bucket=bucket, Key=key, Body=body, ContentType="application/json",
                               ServerSideEncryption="AES256", ExpectedBucketOwner=account)
    version = result.get("VersionId")
    require(isinstance(version, str) and version not in ("", "null"), "Object not versioned")
    response = client.get_object(Bucket=bucket, Key=key, VersionId=version, ExpectedBucketOwner=account)
    stream = response["Body"]
    try:
        actual = stream.read(1025)
    finally:
        stream.close()
    require(response.get("VersionId") == version and response.get("ServerSideEncryption") == "AES256" and actual == body,
            "S3 object validation failed")
    return {"status":"pass", "sha256":hashlib.sha256(body).hexdigest(), "versioned":True, "bytes":len(body)}


def invoke_bedrock(client, model):
    response = client.converse(modelId=model, messages=[{"role":"user","content":[{"text":PROMPT}]}],
                               inferenceConfig={"maxTokens":128,"temperature":0})
    require(response.get("stopReason") in ("end_turn", "max_tokens"), "Model did not return text")
    parts = response["output"]["message"]["content"]
    require(isinstance(parts, list) and len(parts) == 1 and set(parts[0]) == {"text"}, "Malformed model content")
    return {"status":"pass", "provider":"bedrock", "text":safe_text(parts[0]["text"])}


class Databricks:
    def __init__(self, config, secrets, client=None, clock=time.monotonic):
        self.config, self.secrets, self.clock = config, secrets, clock
        self.client = client or httpx.Client(timeout=httpx.Timeout(25, connect=5), follow_redirects=False,
                                             trust_env=False, limits=httpx.Limits(max_connections=2))
        self.tokens, self.lock = {}, threading.Lock()

    def _post(self, path, **kwargs):
        # Streaming cap prevents enormous responses and external result URL fetching.
        with self.client.stream("POST", self.config["workspace"] + path, **kwargs) as result:
            require(result.status_code == 200, "Databricks request failed")
            body = bytearray()
            for chunk in result.iter_bytes():
                body.extend(chunk)
                require(len(body) <= 65536, "Databricks response too large")
            parsed = json.loads(body)
        require(isinstance(parsed, dict), "Invalid Databricks result")
        return parsed

    def token(self, purpose):
        with self.lock:
            cached = self.tokens.get(purpose)
            if cached and self.clock() < cached[1]:
                return cached[0]
            self.tokens.pop(purpose, None)
            arn = self.config[purpose + "_secret_arn"]
            result = self.secrets.get_secret_value(SecretId=arn, VersionStage="AWSCURRENT")
            require(result.get("ARN") == arn, "Secret reference mismatch")
            cred = parse_object(result["SecretString"], {"client_id", "client_secret"})
            require(all(isinstance(v, str) and 1 <= len(v) <= 1024 for v in cred.values()), "Malformed OAuth credential")
            response = self._post("/oidc/v1/token", auth=(cred["client_id"], cred["client_secret"]),
                                  data={"grant_type":"client_credentials","scope":"all-apis"})
            token, ttl = response.get("access_token"), response.get("expires_in")
            require(response.get("token_type", "").lower() == "bearer" and isinstance(token, str)
                    and 1 <= len(token) <= 8192 and type(ttl) is int and 60 < ttl <= 7200, "Invalid OAuth token")
            self.tokens[purpose] = (token, self.clock() + min(ttl - 30, 300))
            return token

    def sql(self):
        catalog = self.config["catalog"]  # strict identifier validated before construction
        results = {}
        # No caller-provided query or arbitrary identifiers. Count only bounded synthetic rows.
        for layer, table in (("silver","studio_orders"), ("gold","studio_daily_sales")):
            query = f"SELECT COUNT(*) AS row_count FROM (SELECT 1 FROM {catalog}.{layer}.{table} LIMIT 101) AS bounded"
            body = self._post("/api/2.0/sql/statements", headers={"Authorization":"Bearer " + self.token("sql")},
                              json={"warehouse_id":self.config["warehouse_id"],"statement":query,
                                    "wait_timeout":"20s","on_wait_timeout":"CANCEL","disposition":"INLINE",
                                    "format":"JSON_ARRAY","row_limit":1,"byte_limit":4096})
            require(body.get("status", {}).get("state") == "SUCCEEDED", "Databricks query did not succeed")
            manifest, result = body["manifest"], body["result"]
            require(manifest.get("truncated") is False and manifest.get("total_row_count") == 1
                    and manifest.get("total_chunk_count") == 1 and result.get("next_chunk_index") is None
                    and not result.get("external_links") and not result.get("next_chunk_internal_link"),
                    "Unexpected SQL result shape")
            columns = manifest["schema"]["columns"]
            require(len(columns) == 1 and columns[0]["name"] == "row_count", "Unexpected SQL schema")
            rows = result["data_array"]
            require(isinstance(rows, list) and len(rows) == 1 and len(rows[0]) == 1, "Unexpected SQL rows")
            value = rows[0][0]
            require(isinstance(value, str) and value.isdecimal() and 1 <= int(value) <= 100, "Synthetic row count invalid")
            results[layer] = int(value)
        require(results == {"silver":3,"gold":2}, "Synthetic fixture counts differ")
        return {"status":"pass","counts":results}

    def ai(self):
        name = self.config["endpoint"]
        body = self._post("/serving-endpoints/" + name + "/invocations",
                          headers={"Authorization":"Bearer " + self.token("ai")},
                          json={"messages":[{"role":"user","content":PROMPT}],"max_tokens":128,"temperature":0,"stream":False})
        choices = body["choices"]
        require(isinstance(choices, list) and len(choices) == 1 and
                choices[0].get("finish_reason") in ("stop", "length"), "Invalid AI response")
        message = choices[0]["message"]
        require(message.get("role") == "assistant" and not message.get("tool_calls"), "Invalid AI message")
        return {"status":"pass","provider":"databricks","text":safe_text(message["content"])}

    def close(self):
        self.tokens.clear()
        self.client.close()


class Integrations:
    def __init__(self, runtime, config, databricks=None, clock=time.monotonic):
        self.runtime, self.config, self.clock = runtime, validate(config, runtime.settings.account), clock
        self.databricks = databricks or (Databricks(config["databricks"], runtime.sm) if config["databricks"] else None)
        self.lock, self.last = threading.Lock(), {}

    def enabled(self, name):
        return {"aurora":self.config["migration_role_arn"],"s3":self.config["s3_bucket"],
                "bedrock":self.config["bedrock_model_id"],"databricks-sql":self.databricks,
                "databricks-ai":self.databricks}.get(name) is not None

    def run(self, name):
        from app.telemetry import emit
        started, status = time.monotonic(), "error"
        try:
            result = self._run(name)
            status = "ok"
            return result
        finally:
            emit("integration", name, status, time.monotonic()-started)

    def _run(self, name):
        require(name in OPERATIONS and self.enabled(name), "Integration disabled")
        # Per replica / operation; not a distributed quota. Paid probes operator-only until stricter quotas.
        if not self.lock.acquire(blocking=False):
            raise RuntimeError("Integration busy")
        try:
            now = self.clock()
            require(name not in self.last or now - self.last[name] >= 60, "Probe cooldown")
            self.last[name] = now
            r = self.runtime
            r.identity.get()
            if name == "aurora":
                with r._pool().connection() as conn:
                    with conn.cursor() as cur:
                        cur.execute("SELECT COUNT(*), SUM(total) FROM studio_analytics.studio_orders")
                        count, total = cur.fetchone()
                require(count == 3 and total == Decimal("468"), "Unexpected synthetic database results")
                return {"status":"pass","orders":count,"total":"468.00"}
            if name == "s3":
                bucket = self.config["s3_bucket"]
                require(r.conf.get()["s3_bucket"] == bucket, "SSM bucket reference mismatch")
                return s3_roundtrip(r.session.client("s3", config=Config(connect_timeout=5,read_timeout=10,
                                    retries={"total_max_attempts":1})), r.settings.account, bucket)
            if name == "bedrock":
                return invoke_bedrock(r.session.client("bedrock-runtime", config=Config(connect_timeout=5,read_timeout=25,
                                      retries={"total_max_attempts":1})), self.config["bedrock_model_id"])
            return self.databricks.sql() if name == "databricks-sql" else self.databricks.ai()
        finally:
            self.lock.release()

    def close(self):
        if self.databricks:
            self.databricks.close()
