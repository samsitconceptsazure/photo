import argparse
import json
import subprocess
import tempfile
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from publish_release import validate_inputs, validate_registry, validate_repo, validate_lifecycle, scan_result, get_digest
from release_contract import simulated_digest, validate
from release_env import render

DIGEST="sha256:"+"a"*64
REPO="studio-analytics-lab-frontend"
ACCOUNT="111111111111"  # fictional fixture
def arguments(**kwargs):
    default=dict(account=ACCOUNT,profile="training",prefix="studio-analytics-lab",port=13000,
      scan_timeout=60,node_base="node:22-bookworm-slim@"+DIGEST,
      python_base="python:3.12-slim-bookworm@"+DIGEST,execute=False,
      output=Path("/tmp/not-created-sia-fixture"),confirm_sandbox=None)
    default.update(kwargs)
    return argparse.Namespace(**default)

def scan(status="COMPLETE",counts=None,digest=DIGEST):
    return {"imageId":{"imageDigest":digest},"imageScanStatus":{"status":status},
            "imageScanFindings":{"imageScanCompletedAt":"2026-12-17T00:00:00Z","findingSeverityCounts":counts or {}}}

class RegistryContractTests(unittest.TestCase):
    def test_plan_inputs(self):
        validate_inputs(arguments())
    def test_reject_placeholder_and_default(self):
        for a in (arguments(account="000000000000"),arguments(profile="default")):
            with self.subTest(a=a),self.assertRaises(ValueError):validate_inputs(a)
    def test_reject_mutable_base(self):
        with self.assertRaises(ValueError):validate_inputs(arguments(node_base="node:22-bookworm-slim"))
    def test_reject_missing_confirmation(self):
        with self.assertRaises(ValueError):validate_inputs(arguments(execute=True))
    def test_reject_wrong_prefix(self):
        with self.assertRaises(ValueError):validate_inputs(arguments(prefix="production"))
    def test_registry_scan_config(self):
        config={"scanningConfiguration":{"scanType":"BASIC","rules":[{"scanFrequency":"SCAN_ON_PUSH","repositoryFilters":[{"filter":"studio-analytics-*","filterType":"WILDCARD"}]}]}}
        validate_registry(config,[REPO])
        with self.assertRaises(ValueError):validate_registry(config,["unrelated-repository"])
        config["scanningConfiguration"]["scanType"]="ENHANCED"
        with self.assertRaises(ValueError):validate_registry(config,[REPO])
    def test_repository_strict_immutable(self):
        r={"repositoryUri":f"{ACCOUNT}.dkr.ecr.us-east-1.amazonaws.com/{REPO}","registryId":ACCOUNT,
           "repositoryName":REPO,"imageTagMutability":"IMMUTABLE","encryptionConfiguration":{"encryptionType":"AES256"}}
        validate_repo({"repositories":[r]},ACCOUNT,"us-east-1",REPO)
        r["imageTagMutability"]="IMMUTABLE_WITH_EXCLUSION"
        with self.assertRaises(ValueError):validate_repo({"repositories":[r]},ACCOUNT,"us-east-1",REPO)
    def test_retention_policy(self):
        rule={"selection":{"tagStatus":"untagged","countType":"sinceImagePushed","countUnit":"days","countNumber":14},"action":{"type":"expire"}}
        validate_lifecycle({"repositoryName":REPO,"lifecyclePolicyText":json.dumps({"rules":[rule]})},REPO)
        rule["selection"]["tagStatus"]="any"
        with self.assertRaises(ValueError):
            validate_lifecycle({"repositoryName":REPO,"lifecyclePolicyText":json.dumps({"rules":[rule]})},REPO)
    def test_actual_local_git_plan_no_aws_docker(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td); repo=root/"repo";repo.mkdir()
            def git(*args):
                subprocess.run(["git","-C",str(repo),*args],check=True,capture_output=True)
            git("init","--initial-branch=main");git("config","user.name","Fixture User");git("config","user.email","fixture@example.invalid")
            (repo/"VERSION").write_text("0.1.1\n")
            git("add","VERSION");git("commit","-m","SIA-11: fixture");git("tag","-a","v0.1.1","-m","test")
            output=root/"evidence"
            cli=[sys.executable,str(Path(__file__).resolve().parents[1]/"scripts/publish_release.py"),
                 "--repo",str(repo),"--tag","v0.1.1","--issue","SIA-11","--pr","1","--build","1",
                 "--source-repository","training/sia","--account",ACCOUNT,"--profile","fixture",
                 "--node-base","node:22-bookworm-slim@"+DIGEST,"--python-base","python:3.12-slim-bookworm@"+DIGEST,
                 "--output",str(output)]
            r=subprocess.run(cli,capture_output=True,text=True)
            self.assertEqual(r.returncode,0,r.stderr)
            self.assertEqual(json.loads(r.stdout)["classification"],"PLAN ONLY")
            self.assertFalse(output.exists())
            r=subprocess.run([*cli,"--execute"],capture_output=True,text=True)
            self.assertNotEqual(r.returncode,0)
            self.assertIn("confirm-sandbox",r.stderr)
            self.assertFalse(output.exists())
    def test_registry_digest(self):
        self.assertEqual(get_digest({"imageDetails":[{"imageDigest":DIGEST}]}),DIGEST)
        for d in ({},{"imageDetails":[{"imageDigest":"latest"}]}):
            with self.assertRaises(ValueError):get_digest(d)
    def test_pending_scan(self):
        self.assertIsNone(scan_result(scan("IN_PROGRESS"),DIGEST))
    def test_complete_scan(self):
        self.assertTrue(scan_result(scan(counts={"MEDIUM":3}),DIGEST)["pass"])
    def test_high_and_critical_block(self):
        for severity in ("HIGH","CRITICAL"):
            self.assertFalse(scan_result(scan(counts={severity:1}),DIGEST)["pass"])
    def test_failed_or_unknown_or_wrong_digest(self):
        for d in (scan("FAILED"),scan("UNKNOWN"),scan(digest="sha256:"+"b"*64)):
            with self.assertRaises(ValueError):scan_result(d,DIGEST)
    def test_missing_scan_evidence(self):
        d=scan();del d["imageScanFindings"]["imageScanCompletedAt"]
        with self.assertRaises(ValueError):scan_result(d,DIGEST)
    def test_release_record_compatible(self):
        sha="4"*40
        record={"schema_version":1,"version":"v0.1.1","source_commit":sha,"issue":"SIA-11",
                "pull_request":12,"build_number":25,"source_repository":"training/studio-analytics",
                "created_at":"2026-12-17T00:00:00Z","artifact_mode":"registry-reference",
                "images":{"frontend":{"repository":f"{ACCOUNT}.dkr.ecr.us-east-1.amazonaws.com/{REPO}","digest":DIGEST},
                          "backend":{"repository":f"{ACCOUNT}.dkr.ecr.us-east-1.amazonaws.com/studio-analytics-lab-backend","digest":"sha256:"+"b"*64}}}
        self.assertEqual(validate(record),record)
        env=render(record)
        self.assertIn("FRONTEND_IMAGE="+record["images"]["frontend"]["repository"]+"@"+DIGEST,env)
        record["images"]["frontend"]["digest"]=simulated_digest(sha,25,"frontend")
        with self.assertRaises(ValueError):render(record)
if __name__=="__main__":unittest.main()
