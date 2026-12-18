"""Nonsecret reviewed DEV references; mirrored byte-for-byte in trusted CMP."""
import re


def demand(condition, message="Invalid M08 configuration"):
    if not condition:
        raise ValueError(message)


def match(value, pattern):
    return isinstance(value, str) and re.fullmatch(pattern, value) is not None


def validate(config, account):
    keys = {"approval_ref", "migration_role_arn", "s3_bucket", "bedrock_model_id", "databricks"}
    demand(isinstance(config, dict) and set(config) == keys)
    demand(match(account, r"[0-9]{12}") and account != "000000000000")
    demand(match(config["approval_ref"], r"[A-Z][A-Z0-9]{1,9}-[0-9]+"), "Reviewed change ticket required")
    role = config["migration_role_arn"]
    demand(role is None or match(role, rf"arn:aws:iam::{account}:role/studio-analytics-[a-z0-9-]+-m08-migrate"))
    bucket = config["s3_bucket"]
    demand(bucket is None or match(bucket, r"studio-analytics-[a-z0-9-]{3,45}"))
    model = config["bedrock_model_id"]
    demand(model is None or match(model, r"[a-z0-9][a-z0-9-]*\.[a-z0-9][a-z0-9._:-]{1,150}"))
    db = config["databricks"]
    if db is not None:
        demand(isinstance(db, dict) and set(db) == {"workspace", "warehouse_id", "catalog", "sql_secret_arn",
                                                    "endpoint", "ai_secret_arn"})
        demand(match(db["workspace"], r"https://[a-z0-9-]+\.cloud\.databricks\.com"))
        demand(match(db["warehouse_id"], r"[a-f0-9]{16}"))
        demand(match(db["catalog"], r"studio_analytics_[a-z0-9_]{1,40}"))
        demand(match(db["endpoint"], r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,62}"))
        for kind in ("sql", "ai"):
            demand(match(db[kind + "_secret_arn"],
                         rf"arn:aws:secretsmanager:us-east-1:{account}:secret:studio-analytics/[a-z0-9-]+/dev/databricks-{kind}-[A-Za-z0-9]{{6}}"))
        demand(db["sql_secret_arn"] != db["ai_secret_arn"])
    demand(any(v is not None for k, v in config.items() if k != "approval_ref"), "No M08 operation enabled")
    return config
