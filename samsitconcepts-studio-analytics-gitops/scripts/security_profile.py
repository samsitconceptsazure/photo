"""M07 trusted CMP extension; secure DEV only, never execute Git checkout code."""
import hashlib
import ipaddress
import json
import re

import yaml

from release_contract import require
from integration_contract import validate as validate_m08

FIELDS = {"schema_version", "mode", "account", "role_arn", "secret_arn", "parameter",
          "db_host", "db_name", "db_user", "ca_sha256", "alb_arn", "oidc_client",
          "https_cidrs", "db_cidrs", "edge_cidrs"}


def validate_profile(p, env, account):
    require(isinstance(p, dict) and p.get("schema_version") == 1, "Invalid security profile")
    if p.get("mode") == "disabled":
        require(set(p) == {"schema_version", "mode"}, "Disabled profile has unexpected keys")
        return p
    require(env == "dev" and p.get("mode") == "aws-secure" and set(p) in (FIELDS, FIELDS | {"module08"}),
            "Secure mode is DEV sandbox only")
    require(p["account"] == account and re.fullmatch(r"[0-9]{12}", account) and account != "000000000000", "Account mismatch")
    patterns = {
        "role_arn": rf"arn:aws:iam::{account}:role/studio-analytics-[a-z0-9-]+-m07-api",
        "secret_arn": rf"arn:aws:secretsmanager:us-east-1:{account}:secret:studio-analytics/[a-z0-9-]+/dev/authz-[A-Za-z0-9]{{6}}",
        "parameter": r"/studio-analytics/[a-z0-9-]+/dev/runtime",
        "db_host": r"[a-z0-9-]+\.cluster-[a-z0-9-]+\.us-east-1\.rds\.amazonaws\.com",
        "db_name": r"[a-z][a-z0-9_]{0,62}",
        "db_user": r"studio_analytics_app",
        "ca_sha256": r"[a-f0-9]{64}",
        "alb_arn": rf"arn:aws:elasticloadbalancing:us-east-1:{account}:loadbalancer/app/[a-zA-Z0-9-]+/[a-f0-9]{{16}}",
        "oidc_client": r"[a-zA-Z0-9_.-]+\.apps\.googleusercontent\.com",
    }
    for field, pattern in patterns.items():
        require(isinstance(p[field], str) and re.fullmatch(pattern, p[field]), "Invalid approved reference: " + field)
    for field in ("https_cidrs", "db_cidrs", "edge_cidrs"):
        v = p[field]
        require(isinstance(v, list) and 1 <= len(v) <= 64 and len(set(v)) == len(v), "Explicit network allowlist required")
        for value in v:
            n = ipaddress.ip_network(value)
            require(n.version == 4 and n.prefixlen >= (24 if field == "https_cidrs" else 16), "Network scope too broad")
            require(not n.overlaps(ipaddress.ip_network("169.254.0.0/16")) and not n.is_loopback and not n.is_multicast and not n.is_unspecified, "Prohibited network")
            if field != "https_cidrs":
                require(any(n.subnet_of(ipaddress.ip_network(x)) for x in ("10.0.0.0/8","172.16.0.0/12","192.168.0.0/16")), "Private network required")
    if "module08" in p:
        validate_m08(p["module08"], account)
    return p


def load_profile(root, env, account):
    path = root / "runtime_security" / (env + ".json")
    # Old reviewed bundles with absent profile remain local-demo; new bundles bake this tree.
    if not (root / "runtime_security").exists():
        return {"schema_version": 1, "mode": "disabled"}
    require(path.is_file() and not path.is_symlink(), "Missing security profile")
    def unique(pairs):
        output = {}
        for k, v in pairs:
            require(k not in output, "Duplicate profile key")
            output[k] = v
        return output
    return validate_profile(json.loads(path.read_text(), object_pairs_hook=unique), env, account)


def transform(raw, env, p):
    if p["mode"] == "disabled":
        return raw
    require(env == "dev", "Secure profile DEV only")
    docs = list(yaml.safe_load_all(raw))
    settings = {
        "APP_PROFILE":"aws-secure", "AWS_REGION":"us-east-1", "SANDBOX_ACCOUNT":p["account"],
        "WORKLOAD_ROLE_ARN":p["role_arn"], "AUTHZ_SECRET_ARN":p["secret_arn"],
        "RUNTIME_PARAMETER":p["parameter"], "EXPECTED_DB_HOST":p["db_host"],
        "EXPECTED_DB_NAME":p["db_name"], "EXPECTED_DB_USER":p["db_user"],
        "RDS_CA_PATH":"/etc/studio-rds-ca/global-bundle.pem", "RDS_CA_SHA256":p["ca_sha256"],
        "EXPECTED_ALB_ARN":p["alb_arn"], "OIDC_ISSUER":"https://accounts.google.com",
        "OIDC_CLIENT_ID":p["oidc_client"], "AWS_EC2_METADATA_DISABLED":"true",
        "NO_PROXY":"169.254.170.23", "no_proxy":"169.254.170.23",
    }
    if "module08" in p:
        m08 = p["module08"]
        settings["M08_INTEGRATIONS"] = json.dumps(m08, sort_keys=True, separators=(",",":"))
        if m08["databricks"]:
            settings["LLM_BASE_URL"] = m08["databricks"]["workspace"] + "/serving-endpoints"
    for role in ("api", "ui"):
        namespace = role + "-dev"
        cm = next(x for x in docs if x["kind"] == "ConfigMap" and x["metadata"]["namespace"] == namespace)
        old = cm["metadata"]["name"]
        cm["data"].update(settings if role == "api" else {"APP_PROFILE":"aws-secure"})
        suffix = hashlib.sha256(json.dumps(cm["data"],sort_keys=True).encode()).hexdigest()[:12]
        cm["metadata"]["name"] = "studio-analytics-" + role + "-config-" + suffix
        deploy = next(x for x in docs if x["kind"] == "Deployment" and x["metadata"]["namespace"] == namespace)
        spec = deploy["spec"]["template"]["spec"]
        c = spec["containers"][0]
        require(c["envFrom"][0]["configMapRef"]["name"] == old, "Unexpected config reference")
        c["envFrom"][0]["configMapRef"]["name"] = cm["metadata"]["name"]
        if role == "api":
            spec["volumes"].append({"name":"rds-ca","configMap":{"name":"studio-rds-ca","items":[{"key":"global-bundle.pem","path":"global-bundle.pem"}]}})
            c["volumeMounts"].append({"name":"rds-ca","mountPath":"/etc/studio-rds-ca","readOnly":True})
            c["readinessProbe"]["timeoutSeconds"] = 15
    def rule(cidrs, port):
        return {"to":[{"ipBlock":{"cidr":c}} for c in cidrs],"ports":[{"protocol":"TCP","port":port}]}
    def net(name, role, typ, rules):
        return {"apiVersion":"networking.k8s.io/v1","kind":"NetworkPolicy",
                "metadata":{"name":name,"namespace":role+"-dev","annotations":{"argocd.argoproj.io/sync-wave":"-2"}},
                "spec":{"podSelector":{"matchLabels":{"app.kubernetes.io/name":"studio-analytics-"+role}},
                        "policyTypes":[typ],typ.lower():rules}}
    docs.append(net("m07-api-approved-egress","api","Egress",[
        rule(["169.254.170.23/32"],80),rule(p["https_cidrs"],443),rule(p["db_cidrs"],5432)]))
    docs.append(net("m07-ui-approved-edge","ui","Ingress",[{
        "from":[{"ipBlock":{"cidr":c}} for c in p["edge_cidrs"]],"ports":[{"protocol":"TCP","port":3000}]}]))
    for x in docs:
        if x["kind"] == "Job" and x["metadata"]["annotations"].get("argocd.argoproj.io/hook") == "PostSync":
            cmd = x["spec"]["template"]["spec"]["containers"][0]["command"]
            cmd[2] = cmd[2].replace("demand('API connected' in html and 'SYN-1001' in html and 'API unavailable' not in html)",
                """demand('SYN-1001' not in html and 'Access restricted' in html)
import urllib.error
try:
    get('/api/dashboard')
    raise RuntimeError('Unauthenticated dashboard accepted')
except urllib.error.HTTPError as error:
    demand(error.code==401)""").replace("PostSync smoke PASS; private synthetic data, not DB/SSO/ECR validation",
                "PostSync secure smoke PASS; authenticated browser/SSO test still required")
    # Pre-existing platform-owned prerequisites; no Sync-wave assumption for PreSync.
    if "module08" in p and p["module08"]["migration_role_arn"]:
        job = next(x for x in docs if x["kind"] == "Job" and x["metadata"]["annotations"].get("argocd.argoproj.io/hook") == "PreSync")
        spec = job["spec"]["template"]["spec"]
        spec["serviceAccountName"] = "studio-analytics-migrate"
        job["spec"]["template"]["metadata"]["labels"]["studio-analytics/migration"] = "approved"
        c = spec["containers"][0]
        # Extract release expectation from the prior generated metadata script safely, without exec.
        import ast
        assignment = next(n for n in ast.parse(c["command"][2]).body if isinstance(n, ast.Assign))
        expected = ast.literal_eval(assignment.value)
        c["command"] = ["python","-m","app.migrate"]
        m = {k:settings[k] for k in ("SANDBOX_ACCOUNT","AWS_REGION","AWS_EC2_METADATA_DISABLED",
             "EXPECTED_DB_HOST","EXPECTED_DB_NAME","RDS_CA_PATH","RDS_CA_SHA256","NO_PROXY","no_proxy")}
        m.update({"ENVIRONMENT":"dev","M08_MIGRATION_ROLE":p["module08"]["migration_role_arn"],
                  "M08_RELEASE_EXPECTED":json.dumps(expected,sort_keys=True)})
        c["env"] = [{"name":k,"value":v} for k,v in m.items()]
        c["volumeMounts"] = [{"name":"rds-ca","mountPath":"/etc/studio-rds-ca","readOnly":True}]
        spec["volumes"] = [{"name":"rds-ca","configMap":{"name":"studio-rds-ca","items":[{"key":"global-bundle.pem","path":"global-bundle.pem"}]}}]
    require(not any(x["kind"] in ("Ingress","Secret") for x in docs), "Public ingress or secrets forbidden")
    return yaml.safe_dump_all(docs, sort_keys=False)
