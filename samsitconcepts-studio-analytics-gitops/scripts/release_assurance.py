#!/usr/bin/env python3
"""M09: verify independently curated evidence. No AWS, Kubernetes or Git writes."""
import argparse
import hashlib
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

from release_contract import require, SHA, ISSUE, matches

SCENARIOS = tuple(f"T{i:02d}" for i in range(1, 26))
DEV_GATE = ("T01", "T02", "T03", "T04", "T05", "T06", "T08", "T10", "T11", "T12", "T21", "T22")
RECOVERY = ("R01", "R02", "R03", "R04", "R05", "R06", "R07")
ROLES = ("product_owner", "technical_lead", "security_engineer", "qa_engineer", "database_engineer", "sre", "release_manager")
READY = ("qa_signoff", "security_review", "digest_verification", "protected_pr", "database_readiness", "monitoring_readiness", "rollback_readiness")
HEX = re.compile(r"[a-f0-9]{64}")
REF = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:@/-]{0,127}")


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def stamp(s):
    require(isinstance(s, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", s), "Use UTC timestamp ending Z")
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def read_json(p):
    require(p.is_file() and not p.is_symlink() and p.stat().st_size <= 262144, "Missing/oversized trusted record")
    def unique(pairs):
        result = {}
        for k, v in pairs:
            require(k not in result, "Duplicate evidence key")
            result[k] = v
        return result
    return json.loads(p.read_text(), object_pairs_hook=unique)


def validate_policy(p):
    require(isinstance(p, dict) and set(p) == {"version", "role_members"} and p["version"] == 1, "Invalid M09 assurance policy")
    require(isinstance(p["role_members"], dict) and set(p["role_members"]) == set(ROLES), "All seven independent roles required")
    for members in p["role_members"].values():
        require(isinstance(members, list) and members and all(matches(REF, v) for v in members)
                and len(members) == len(set(members)), "Invalid role member allowlist")


def required(lock):
    if lock["change"]["action"] == "rollback":
        return RECOVERY, lock["environment"]
    return (SCENARIOS, "qa") if lock["environment"] == "prod" else (DEV_GATE, "dev")


def check_file(bundle, key, sha):
    require(matches(HEX, sha), "Invalid artifact checksum")
    p = bundle / "artifacts" / (key + ".txt")
    require(p.is_file() and not p.is_symlink() and 0 < p.stat().st_size <= 1048576, "Evidence artifact missing/oversized")
    require(hashlib.sha256(p.read_bytes()).hexdigest() == sha, "Evidence artifact hash mismatch")


def verify(lock, fingerprint, bundle, policy, legacy_approval, envelope_sha):
    validate_policy(policy)
    require(lock["release"]["artifact_mode"] == "registry-reference", "Live gate requires registry release")
    require(matches(HEX, fingerprint) and matches(HEX, envelope_sha), "Invalid trusted fingerprints")
    require(bundle.is_dir() and not bundle.is_symlink() and not any(p.is_symlink() for p in bundle.rglob("*")), "Missing or symlinked M09 evidence bundle")
    report = read_json(bundle / "report.json")
    approval = read_json(bundle / "authorization.json")
    ids, source = required(lock)
    require(set(report) == {"schema_version", "scope", "source_environment", "source_revision", "release_sha256",
        "config_sha256", "envelope_sha256", "observations"}, "Unexpected report fields")
    require(report["schema_version"] == 1 and report["scope"] == "live-training-sandbox", "Simulated or local evidence cannot authorize a release")
    require(report["source_environment"] == source and matches(SHA, report["source_revision"]), "Incorrect upstream environment/revision")
    require(report["release_sha256"] == digest(lock["release"]) and report["config_sha256"] == fingerprint
            and report["envelope_sha256"] == envelope_sha, "Evidence not bound to exact release, config and signed envelope")
    require(set(approval) == {"schema_version","decision","environment","action","lock_sha256","report_sha256",
        "config_sha256","change_ticket","author","approvers","approved_at","window_start","window_end","readiness","previous_revision"},
        "Unexpected authorization fields")
    require(approval["schema_version"] == 1 and approval["decision"] == "APPROVED" and approval["environment"] == lock["environment"]
            and approval["action"] == lock["change"]["action"], "Release not authorized for target/action")
    require(approval["lock_sha256"] == digest(lock) and approval["report_sha256"] == digest(report)
            and approval["config_sha256"] == fingerprint, "Approval does not bind exact lock, report and config")
    require(matches(ISSUE, approval["change_ticket"]) and approval["change_ticket"] == legacy_approval["change_ticket"], "Change ticket mismatch")
    require(approval["previous_revision"] == lock["change"]["previous_revision"], "Recovery target revision mismatch")
    approved = stamp(approval["approved_at"])
    start, end = stamp(approval["window_start"]), stamp(approval["window_end"])
    require(approved <= start < end and end - approved <= timedelta(hours=24), "Release window must fit 24 hours from approval")
    require(matches(REF, approval["author"]), "Actual PR author reference required")
    approvers = approval["approvers"]
    require(isinstance(approvers, dict) and set(approvers) == set(ROLES), "Missing required reviewer roles")
    require(all(matches(REF, who) and who in policy["role_members"][role] for role, who in approvers.items()), "Reviewer not in approved role")
    require(len(set(approvers.values())) == len(ROLES) and approval["author"] not in approvers.values(), "Segregation of duties violated")
    require(set(legacy_approval["reviewers"]) <= set(approvers.values()), "Legacy approval reviewers not authorized")
    rows = report["observations"]
    require(isinstance(rows, dict) and set(rows) == set(ids), "Required scenario coverage incomplete or unexpected")
    for key, row in rows.items():
        require(isinstance(row, dict) and set(row) == {"status","observed_at","artifact_sha256"}
                and row["status"] == "PASS", "Required validation did not pass")
        when = stamp(row["observed_at"])
        require(approved - timedelta(hours=48) <= when <= approved, "Validation evidence stale or after approval")
        check_file(bundle, key, row["artifact_sha256"])
    checks = approval["readiness"]
    require(isinstance(checks, dict) and set(checks) == set(READY), "Required release readiness evidence missing")
    for key, checksum in checks.items():
        check_file(bundle, key, checksum)
    return approval


def window_code(approval):
    # Continuous comparison stays possible after expiry. A new full sync must
    # pass this PreSync check before all migration/rollout waves.
    start, end = approval["window_start"], approval["window_end"]
    stamp(start); stamp(end)
    return ("from datetime import datetime, timezone\n"
            "now=datetime.now(timezone.utc)\n"
            f"start=datetime.fromisoformat({start.replace('Z', '+00:00')!r})\n"
            f"end=datetime.fromisoformat({end.replace('Z', '+00:00')!r})\n"
            "if not start <= now < end: raise SystemExit('Release window closed')\n"
            "print('M09 release window open; full sync only')\n")


def draft(lock, fingerprint, envelope_sha):
    ids, source = required(lock)
    return {"schema_version": 1, "scope": "PENDING", "source_environment": source,
            "source_revision": "", "release_sha256": digest(lock["release"]),
            "config_sha256": fingerprint, "envelope_sha256": envelope_sha,
            "observations": {key: {"status":"NOT_RUN","observed_at":"","artifact_sha256":""} for key in ids}}


if __name__ == "__main__":
    from gitops_release import read_lock
    from argocd_generate import config_fingerprint, approval_check
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("command", choices=("draft", "verify"))
    for name in ("repo", "trusted", "store"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--env", choices=("dev","qa","prod"), required=True)
    p.add_argument("--policy", type=Path)
    p.add_argument("--out", type=Path)
    a = p.parse_args()
    try:
        lock = read_lock(a.repo, a.env)
        require(lock["release"] is not None, "No release")
        require(a.env != "dev" or lock["change"]["action"] == "rollback", "Automatic DEV promotion retains signed M06 gate")
        fp = config_fingerprint(a.trusted)
        require(config_fingerprint(a.repo) == fp, "Checkout differs from trusted config")
        e = a.store / "releases" / digest(lock["release"]) / "security-envelope.json"
        envelope_sha = hashlib.sha256(e.read_bytes()).hexdigest()
        if a.command == "draft":
            require(a.out is not None, "Draft needs --out")
            with a.out.open("x") as f:
                json.dump(draft(lock, fp, envelope_sha), f, indent=2)
            print("PENDING draft only; independent custodian collects evidence")
        else:
            legacy = read_json(a.store / "approvals" / (a.env + ".json"))
            approval_check(lock, a.env, fp, legacy)
            require(a.policy is not None, "Trusted policy required")
            policy = read_json(a.policy)["release_assurance"]
            approval = verify(lock, fp, a.store / "assurance" / digest(lock), policy, legacy, envelope_sha)
            now = datetime.now(timezone.utc)
            require(stamp(approval["window_start"]) <= now < stamp(approval["window_end"]), "Outside authorized release window")
            print("M09 records and window valid. CMP independently verifies signature; no deployment performed.")
    except (ValueError, OSError, KeyError, TypeError, AttributeError) as exc:
        p.exit(2, "BLOCKED: " + (str(exc) if isinstance(exc, ValueError) else type(exc).__name__)[:200] + "\n")
