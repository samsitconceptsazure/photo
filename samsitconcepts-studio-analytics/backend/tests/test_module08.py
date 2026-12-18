"""Local Alembic execution, actual HTTP route checks and SDK/API mock contracts."""
import io
import json
from types import SimpleNamespace
from unittest.mock import MagicMock

import boto3
import httpx
import pytest
import sqlalchemy as sa
from alembic.runtime.migration import MigrationContext
from botocore.response import StreamingBody
from botocore.stub import Stubber
from fastapi.testclient import TestClient

from app.integration_contract import validate
from app.integrations import PROMPT, Databricks, Integrations, invoke_bedrock, s3_roundtrip
from app.main import create_app
from app.migrate import HEAD, upgrade
from app.secure_runtime import SecurityError

ACCOUNT = "111111111111"
BUCKET = "studio-analytics-fixture"
MODEL = "example.synthetic-model-v1:0"
DBX = {"workspace":"https://dbc-fictional.cloud.databricks.com","warehouse_id":"1234567890abcdef",
       "catalog":"studio_analytics_fixture","sql_secret_arn":f"arn:aws:secretsmanager:us-east-1:{ACCOUNT}:secret:studio-analytics/fixture/dev/databricks-sql-AbCd12",
       "endpoint":"synthetic-chat","ai_secret_arn":f"arn:aws:secretsmanager:us-east-1:{ACCOUNT}:secret:studio-analytics/fixture/dev/databricks-ai-EfGh34"}
CFG = {"approval_ref":"LAB-29","migration_role_arn":f"arn:aws:iam::{ACCOUNT}:role/studio-analytics-fixture-m08-migrate",
       "s3_bucket":BUCKET,"bedrock_model_id":MODEL,"databricks":DBX}


def test_alembic_expand_and_repeat():
    engine=sa.create_engine("sqlite://")
    with engine.begin() as conn:
        upgrade(conn,"m08_01_orders")
        assert conn.execute(sa.text("select count(*),sum(total) from studio_orders")).one()==(3,468)
        assert "delivery_status" not in {c["name"] for c in sa.inspect(conn).get_columns("studio_orders")}
    with engine.begin() as conn:
        upgrade(conn)
        upgrade(conn)
        assert MigrationContext.configure(conn).get_current_revision()==HEAD
        assert "delivery_status" in {c["name"] for c in sa.inspect(conn).get_columns("studio_orders")}
        assert conn.execute(sa.text("select count(*),sum(total) from studio_orders")).one()==(3,468)
    engine.dispose()


def test_migration_downgrade_blocked():
    from alembic import command

    from app.migrate import migration_config
    engine=sa.create_engine("sqlite://")
    with engine.begin() as conn:
        upgrade(conn)
        with pytest.raises(RuntimeError):
            command.downgrade(migration_config(conn),"base")
        assert MigrationContext.configure(conn).get_current_revision()==HEAD
    engine.dispose()


@pytest.mark.parametrize("update", [{"approval_ref":"no"}, {"migration_role_arn":"arn:aws:iam::222222222222:role/other"},
    {"s3_bucket":"another-bucket"}, {"bedrock_model_id":"*"}, {"databricks":{**DBX,"workspace":"https://evil.example"}},
    {"databricks":{**DBX,"catalog":"dpf_reporting"}}, {"databricks":{**DBX,"endpoint":"../admin"}},
    {"databricks":{**DBX,"sql_secret_arn":DBX["ai_secret_arn"]}}])
def test_invalid_config(update):
    with pytest.raises(ValueError):
        validate({**CFG,**update},ACCOUNT)


def client(name):
    return boto3.client(name,region_name="us-east-1",aws_access_key_id="fixture",aws_secret_access_key="fixture")


def test_s3_actual_sdk_contract(monkeypatch):
    monkeypatch.setattr("app.integrations.uuid.uuid4",lambda:SimpleNamespace(hex="a"*32))
    c=client("s3")
    stub=Stubber(c)
    key="m08/dev/synthetic/"+"a"*32+".json"
    body=b'{"data_mode":"synthetic","orders":3,"revenue":468}'
    base={"Bucket":BUCKET,"ExpectedBucketOwner":ACCOUNT}
    stub.add_response("get_bucket_versioning",{"Status":"Enabled"},base)
    stub.add_response("put_object",{"VersionId":"fixture-version"},{**base,"Key":key,"Body":body,"ContentType":"application/json","ServerSideEncryption":"AES256"})
    stub.add_response("get_object",{"VersionId":"fixture-version","ServerSideEncryption":"AES256","Body":StreamingBody(io.BytesIO(body),len(body))},{**base,"Key":key,"VersionId":"fixture-version"})
    with stub:
        result=s3_roundtrip(c,ACCOUNT,BUCKET)
        assert result["versioned"] is True and result["bytes"]==len(body)
        stub.assert_no_pending_responses()


def test_s3_versioning_denied():
    c=MagicMock()
    c.get_bucket_versioning.return_value={"Status":"Suspended"}
    with pytest.raises(SecurityError):
        s3_roundtrip(c,ACCOUNT,BUCKET)
    c.put_object.assert_not_called()


def test_s3_corrupt_content():
    c=MagicMock()
    c.get_bucket_versioning.return_value={"Status":"Enabled"}
    c.put_object.return_value={"VersionId":"v"}
    c.get_object.return_value={"VersionId":"v","ServerSideEncryption":"AES256","Body":io.BytesIO(b"bad")}
    with pytest.raises(SecurityError):
        s3_roundtrip(c,ACCOUNT,BUCKET)


def test_bedrock_sdk_contract():
    c=client("bedrock-runtime")
    stub=Stubber(c)
    request={"modelId":MODEL,"messages":[{"role":"user","content":[{"text":PROMPT}]}],"inferenceConfig":{"maxTokens":128,"temperature":0}}
    stub.add_response("converse",{"output":{"message":{"role":"assistant","content":[{"text":"Three synthetic orders."}]}},
                                 "stopReason":"end_turn","usage":{"inputTokens":15,"outputTokens":5,"totalTokens":20},
                                 "metrics":{"latencyMs":10}},request)
    with stub:
        assert invoke_bedrock(c,MODEL)["text"]=="Three synthetic orders."
        stub.assert_no_pending_responses()


def test_bedrock_bad_result():
    c=MagicMock()
    c.converse.return_value={"stopReason":"guardrail_intervened"}
    with pytest.raises(SecurityError):
        invoke_bedrock(c,MODEL)


def test_bedrock_throttled_no_retry():
    c=client("bedrock-runtime")
    stub=Stubber(c)
    stub.add_client_error("converse",service_error_code="ThrottlingException",http_status_code=429)
    with stub, pytest.raises(c.exceptions.ThrottlingException):
        invoke_bedrock(c,MODEL)


def fake_dbx(mode="ok"):
    requests=[]
    def handle(request):
        requests.append(request)
        path=request.url.path
        assert request.url.host=="dbc-fictional.cloud.databricks.com"
        if path.endswith("/token"):
            assert "grant_type=client_credentials" in request.content.decode()
            assert request.headers["authorization"].startswith("Basic ")
            if mode=="auth":
                return httpx.Response(401)
            return httpx.Response(200,json={"access_token":"fixture", "token_type":"Bearer","expires_in":3600})
        assert request.headers["authorization"]=="Bearer fixture"
        data=json.loads(request.content)
        if path.endswith("/statements"):
            assert data["on_wait_timeout"]=="CANCEL" and data["disposition"]=="INLINE"
            count="3" if ".silver." in data["statement"] else "2"
            return httpx.Response(200,json={"status":{"state":"FAILED" if mode=="sql_failed" else "SUCCEEDED"},
                      "manifest":{"truncated":mode=="truncated","total_row_count":1,"total_chunk_count":1,"schema":{"columns":[{"name":"row_count"}]}},
                      "result":{"data_array":[["99" if mode=="wrong" else count]]}})
        assert path=="/serving-endpoints/synthetic-chat/invocations"
        assert data["messages"][0]["content"]==PROMPT and data["max_tokens"]==128 and not data["stream"]
        if mode=="redirect":
            return httpx.Response(307,headers={"Location":"https://evil.example"})
        return httpx.Response(200,json={"choices":[{"finish_reason":"stop","message":{"role":"assistant","content":"" if mode=="bad_ai" else "Fixture summary"}}]})
    sm=MagicMock()
    sm.get_secret_value.side_effect=lambda SecretId,VersionStage:{"ARN":SecretId,"SecretString":json.dumps({"client_id":"fixture","client_secret":"fixture-value"})}
    api=Databricks(DBX,sm,httpx.Client(transport=httpx.MockTransport(handle),follow_redirects=False,trust_env=False))
    return api,requests


def test_databricks_sql_and_ai_separate_oauth():
    api,requests=fake_dbx()
    assert api.sql()["counts"]=={"silver":3,"gold":2}
    assert api.ai()["text"]=="Fixture summary"
    assert sum(r.url.path.endswith("/token") for r in requests)==2
    assert api.secrets.get_secret_value.call_count==2
    api.close()


@pytest.mark.parametrize("mode,method",[("auth","sql"),("sql_failed","sql"),("truncated","sql"),("wrong","sql"),
                                         ("redirect","ai"),("bad_ai","ai")])
def test_dbx_failures(mode,method):
    api,_=fake_dbx(mode)
    with pytest.raises(SecurityError):
        getattr(api,method)()
    api.close()


def test_cooldown_and_disabled():
    runtime=MagicMock()
    runtime.settings.account=ACCOUNT
    api=MagicMock()
    api.ai.return_value={"status":"pass"}
    x=Integrations(runtime,CFG,databricks=api,clock=lambda:100)
    assert x.run("databricks-ai")=={"status":"pass"}
    with pytest.raises(SecurityError):
        x.run("databricks-ai")
    api.ai.assert_called_once()
    with pytest.raises(SecurityError):
        x.run("not-allowed")


def test_endpoint_fail_closed():
    assert TestClient(create_app("local-demo")).get("/integrations/aurora").status_code==404
    runtime=MagicMock()
    with TestClient(create_app("aws-secure", runtime)) as c:
        assert c.get("/integrations/aurora").status_code==401
        assert c.get("/integrations/aurora",headers={"x-amzn-oidc-data":"fixture"}).status_code==404
        i=MagicMock()
        i.enabled.return_value=True
        i.run.return_value={"status":"pass","orders":3,"total":"468.00"}
        c.app.state.integrations=i
        assert c.get("/integrations/aurora",headers={"x-amzn-oidc-data":"fixture"}).json()["orders"]==3
        i.run.side_effect=RuntimeError("private data")
        assert c.get("/integrations/aurora",headers={"x-amzn-oidc-data":"fixture"}).status_code==503
