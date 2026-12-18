"""Render reviewed platform resources separately BEFORE Argo sync; no apply."""
import argparse
import json
from pathlib import Path

import yaml

from security_profile import validate_profile


def resources(profile):
    p = validate_profile(profile, "dev", profile["account"])
    if not p.get("module08", {}).get("migration_role_arn"):
        raise ValueError("Migration disabled")
    ns = "api-dev"
    def rule(cidrs, port):
        return {"to":[{"ipBlock":{"cidr":c}} for c in cidrs],"ports":[{"protocol":"TCP","port":port}]}
    return [
        {"apiVersion":"v1","kind":"ServiceAccount","metadata":{"name":"studio-analytics-migrate","namespace":ns},
         "automountServiceAccountToken":False},
        {"apiVersion":"networking.k8s.io/v1","kind":"NetworkPolicy",
         "metadata":{"name":"m08-migration-egress","namespace":ns},
         "spec":{"podSelector":{"matchLabels":{"studio-analytics/migration":"approved"}},"policyTypes":["Ingress","Egress"],
                 "ingress":[],"egress":[
                     {"to":[{"namespaceSelector":{"matchLabels":{"kubernetes.io/metadata.name":"kube-system"}},
                             "podSelector":{"matchLabels":{"k8s-app":"kube-dns"}}}],
                      "ports":[{"protocol":"UDP","port":53},{"protocol":"TCP","port":53}]},
                     rule(["169.254.170.23/32"],80),rule(p["https_cidrs"],443),rule(p["db_cidrs"],5432)]}}
    ]


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("profile", type=Path)
    print(yaml.safe_dump_all(resources(json.loads(a.parse_args().profile.read_text())),sort_keys=False))
