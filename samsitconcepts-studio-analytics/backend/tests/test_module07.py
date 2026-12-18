"""Actual signature verification, SDK boundary mocks and HTTP tests; no cloud calls."""
import base64
import hashlib
import json
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature
from fastapi.testclient import TestClient

from app.main import create_app
from app.oidc import AlbVerifier, InvalidClaims
from app.secure_runtime import (
    Runtime,
    SecurityError,
    Settings,
    TTLCache,
    connection_kwargs,
    get_allowed,
    get_config,
    pod_identity_session,
)

S = Settings("111111111111", "arn:aws:iam::111111111111:role/studio-analytics-fixture-m07-api",
             "arn:aws:secretsmanager:us-east-1:111111111111:secret:studio-analytics/fixture/dev/authz-AbCd12",
             "/studio-analytics/fixture/dev/runtime", "fixture.cluster-abcd.us-east-1.rds.amazonaws.com",
             "studio", "studio_analytics_app", "/etc/studio-rds-ca/global-bundle.pem", "a"*64,
             "arn:aws:elasticloadbalancing:us-east-1:111111111111:loadbalancer/app/fixture/1234567890abcdef",
             "https://accounts.google.com", "fixture.apps.googleusercontent.com")
KEY = ec.generate_private_key(ec.SECP256R1())
HEADER = {"alg":"ES256", "signer": S.alb_arn, "iss": S.oidc_issuer, "client": S.oidc_client,
          "kid":"12345678-1234-1234-1234-123456789abc", "exp":2000}


def enc(value):
    return base64.urlsafe_b64encode(value).decode().rstrip("=")


def token(header=None, sub="fixture-user", key=KEY):
    head = enc(json.dumps(header if header is not None else HEADER).encode())
    body = enc(json.dumps({"sub":sub}).encode())
    der = key.sign((head+"."+body).encode(), ec.ECDSA(hashes.SHA256()))
    r, s = decode_dss_signature(der)
    return head+"."+body+"."+enc(r.to_bytes(32,"big")+s.to_bytes(32,"big"))


def verifier():
    return AlbVerifier(S.alb_arn, S.oidc_issuer, S.oidc_client, keys=lambda _:KEY.public_key(), clock=lambda:1000)


def test_real_ecdsa():
    assert verifier().verify(token()) == "fixture-user"


@pytest.mark.parametrize("name,value",[("alg","none"),("signer","other"),("client","other"),("iss","other"),("exp",999),("kid","../../bad")])
def test_bad_claims(name,value):
    with pytest.raises(InvalidClaims):
        verifier().verify(token({**HEADER,name:value}))


def test_wrong_signature_and_subject():
    with pytest.raises(InvalidClaims):
        verifier().verify(token(key=ec.generate_private_key(ec.SECP256R1())))
    with pytest.raises(InvalidClaims):
        verifier().verify(token(sub="bad subject"))


def test_secret_scope_and_duplicate():
    client=MagicMock()
    client.get_secret_value.return_value={"ARN":S.secret_arn,"SecretString":'{"allowed_subjects":["fixture-user"]}'}
    assert get_allowed(client,S.secret_arn)=={"fixture-user"}
    client.get_secret_value.assert_called_once_with(SecretId=S.secret_arn,VersionStage="AWSCURRENT")
    client.get_secret_value.return_value["SecretString"]='{"allowed_subjects":["fixture-user"],"allowed_subjects":["other"]}'
    with pytest.raises(SecurityError):
        get_allowed(client,S.secret_arn)
    client.get_secret_value.return_value["ARN"]="wrong"
    with pytest.raises(SecurityError):
        get_allowed(client,S.secret_arn)


def config():
    return {"db_host":S.db_host,"db_name":S.db_name,"db_user":S.db_user,"db_port":5432,"s3_bucket":None}


def test_ssm_scope():
    client=MagicMock()
    client.get_parameter.return_value={"Parameter":{"Name":S.parameter,"Type":"SecureString","Value":json.dumps(config())}}
    assert get_config(client,S)==config()
    client.get_parameter.assert_called_once_with(Name=S.parameter,WithDecryption=True)
    client.get_parameter.return_value["Parameter"]["Value"]=json.dumps({**config(),"db_user":"master"})
    with pytest.raises(SecurityError):
        get_config(client,S)


def test_cache_stale_fails_closed():
    now=[0]
    load=MagicMock(side_effect=["ok",RuntimeError("unavailable"),"new"])
    cache=TTLCache(load,60,lambda:now[0])
    assert cache.get()==cache.get()=="ok"
    now[0]=61
    with pytest.raises(RuntimeError):
        cache.get()
    assert cache.get()=="new"


def test_auth_token_fresh_and_ca(tmp_path):
    ca=tmp_path/"ca.pem"
    ca.write_text("fixture not a real CA")
    settings=replace(S,ca_path=str(ca),ca_sha256=hashlib.sha256(ca.read_bytes()).hexdigest())
    rds=MagicMock()
    rds.generate_db_auth_token.side_effect=["fixture-token-one","fixture-token-two"]
    one,two=(connection_kwargs(rds,config(),settings) for _ in range(2))
    assert one["password"]!=two["password"] and rds.generate_db_auth_token.call_count==2
    assert one["sslmode"]=="verify-full" and one["sslrootcert"]==str(ca)
    ca.write_text("changed")
    with pytest.raises(SecurityError):
        connection_kwargs(rds,config(),settings)


def test_provider_guard():
    env={"AWS_EC2_METADATA_DISABLED":"true","AWS_CONTAINER_CREDENTIALS_FULL_URI":"http://169.254.170.23/v1/credentials",
         "AWS_CONTAINER_AUTHORIZATION_TOKEN_FILE":"/var/run/secrets/pods.eks.amazonaws.com/serviceaccount/eks-pod-identity-token"}
    factory=MagicMock()
    factory.return_value.get_credentials.return_value=SimpleNamespace(method="container-role")
    assert pod_identity_session(S,env,factory) is factory.return_value
    for override in [{"AWS_ACCESS_KEY_ID":"fake"},{"AWS_CONTAINER_CREDENTIALS_FULL_URI":"http://169.254.169.254"},{"AWS_EC2_METADATA_DISABLED":"false"},{"AWS_ENDPOINT_URL_STS":"https://example.invalid"}]:
        with pytest.raises(SecurityError):
            pod_identity_session(S,{**env,**override},factory)
    factory.return_value.get_credentials.return_value=SimpleNamespace(method="iam-role")
    with pytest.raises(SecurityError):
        pod_identity_session(S,env,factory)


def test_runtime_role_and_access():
    session=MagicMock()
    runtime=Runtime(S,session,verifier())
    runtime.sts=MagicMock()
    runtime.sts.get_caller_identity.return_value={"Account":S.account,"Arn":"arn:aws:sts::111111111111:assumed-role/studio-analytics-fixture-m07-api/session"}
    runtime.sm=MagicMock()
    runtime.sm.get_secret_value.return_value={"ARN":S.secret_arn,"SecretString":'{"allowed_subjects":["fixture-user"]}'}
    assert runtime.authorize(token())
    with pytest.raises(SecurityError):
        runtime.authorize(token(sub="not-allowed"))
    runtime.identity.deadline=0
    runtime.sts.get_caller_identity.return_value["Arn"]="wrong"
    with pytest.raises(SecurityError):
        runtime.authorize(token())


def test_secure_http():
    rt=MagicMock()
    rt.authorize.side_effect=lambda value: verifier().verify(value)=="fixture-user"
    with TestClient(create_app("aws-secure",rt)) as client:
        assert client.get("/dashboard").status_code==401
        assert client.get("/dashboard",headers={"x-amzn-oidc-identity":"fixture-user"}).status_code==401
        assert client.get("/dashboard",headers={"x-amzn-oidc-data":token(sub="other")}).status_code==403
        response=client.get("/dashboard",headers={"x-amzn-oidc-data":token()})
        assert response.status_code==200 and response.headers["cache-control"]=="no-store"
        assert client.get("/dashboard",headers={"x-amzn-oidc-data":"bad"}).status_code==401
        rt.readiness.side_effect=RuntimeError("private confidential detail")
        response=client.get("/health/ready")
        assert response.status_code==503 and "confidential" not in response.text
        assert client.get("/health/live").status_code==200
    rt.close.assert_called_once()
