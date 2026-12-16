"""Shared release-lock format v1. Copied into application and GitOps repos."""
import hashlib
import re
from datetime import datetime

ISSUE=re.compile(r"[A-Z][A-Z0-9]{1,9}-[1-9][0-9]*")
SHA=re.compile(r"[0-9a-f]{40}")
DIGEST=re.compile(r"sha256:[0-9a-f]{64}")
NAME=re.compile(r"[a-z0-9][a-z0-9_-]*/[a-z0-9][a-z0-9_-]*")
ECR=re.compile(r"(?P<account>[0-9]{12})\.dkr\.ecr\.[a-z]{2}(?:-gov)?-[a-z]+-[0-9]\.amazonaws\.com/[a-z0-9]+(?:[._/-][a-z0-9]+)*")
SEMVER=re.compile(r"v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?")
FIELDS={"schema_version","version","source_commit","issue","pull_request","build_number","source_repository","created_at","artifact_mode","images"}
PLACEHOLDER="000000000000.dkr.ecr.us-east-1.amazonaws.com"
COMPONENTS=("frontend","backend")

def require(ok,message):
    if not ok: raise ValueError(message)

def matches(pattern,val): return isinstance(val,str) and pattern.fullmatch(val) is not None

def valid_semver(value):
    if not isinstance(value,str): return False
    m=SEMVER.fullmatch(value)
    if not m:return False
    return not any(s.isdigit() and len(s)>1 and s.startswith("0") for s in (m[4] or "").split("."))

def simulated_digest(commit,build,component):
    return "sha256:"+hashlib.sha256(f"SIMULATED/v1/{commit}/{build}/{component}".encode()).hexdigest()

def validate(record):
    require(isinstance(record,dict) and set(record)==FIELDS,"Release object has unexpected or missing fields")
    require(type(record["schema_version"]) is int and record["schema_version"]==1,"Unsupported schema_version")
    require(valid_semver(record["version"]),"Version must be vMAJOR.MINOR.PATCH[-prerelease], no build metadata")
    require(matches(SHA,record["source_commit"]),"Invalid full source SHA")
    require(matches(ISSUE,record["issue"]),"Invalid Jira issue key")
    require(type(record["pull_request"]) is int and record["pull_request"]>0,"PR must be a positive integer")
    require(type(record["build_number"]) is int and record["build_number"]>0,"Build must be a positive integer")
    require(matches(NAME,record["source_repository"]),"Invalid source repository slug")
    try:
        dt=datetime.fromisoformat(record["created_at"].replace("Z","+00:00"))
        require(dt.utcoffset() is not None and dt.utcoffset().total_seconds()==0,"Timestamp must be UTC")
    except (AttributeError,TypeError,ValueError) as e: raise ValueError("Invalid UTC created_at") from e
    mode=record["artifact_mode"]
    require(mode in ("simulation","registry-reference"),"Invalid artifact mode")
    images=record["images"]
    require(isinstance(images,dict) and set(images)==set(COMPONENTS),"Exactly frontend and backend images required")
    for component,entry in images.items():
        require(isinstance(entry,dict) and set(entry)=={"repository","digest"},"Unexpected image fields")
        repo,digest=entry["repository"],entry["digest"]
        require(matches(ECR,repo),"Use an ECR repository URI without a tag or digest")
        require(matches(DIGEST,digest),"Digest must be sha256: plus 64 lowercase hex characters")
        if mode=="simulation":
            require(repo==f"{PLACEHOLDER}/studio-analytics-{component}","Incorrect simulation repository")
            require(digest==simulated_digest(record["source_commit"],record["build_number"],component),"Incorrect simulated digest")
        else:
            require(not repo.startswith("000000000000."),"Placeholder ECR account cannot be used in registry-reference mode")
            require(digest!=simulated_digest(record["source_commit"],record["build_number"],component),"Synthetic digest cannot be used as a registry reference")
    require(images["frontend"]["repository"]!=images["backend"]["repository"],"Use separate ECR repositories")
    require(images["frontend"]["digest"]!=images["backend"]["digest"],"Use independently built frontend/backend digests")
    return record
