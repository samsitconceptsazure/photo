#!/usr/bin/env python3
"""Optional GET-only Bitbucket repository settings snapshot. No mutation or credential persistence."""
import argparse,base64,getpass,json,re
from urllib.parse import urlsplit
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.error import HTTPError,URLError
from pathlib import Path
from bootstrap_repositories import REPOS

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None

def safe_url(url,prefix):
    u=urlsplit(url)
    return (u.scheme=="https" and u.netloc=="api.bitbucket.org" and u.path==prefix and not u.fragment)

def summarize(name,repo,rules):
    # Inspect exact glob main only. Other intersecting project/repository rules require manual review.
    main=[r for r in rules if r.get("branch_match_kind")=="glob" and r.get("pattern")=="main"]
    by={}
    for rule in main:by.setdefault(rule.get("kind"),[]).append(rule)
    def exists(k):return bool(by.get(k))
    def enough(k,n):return any(type(r.get("value")) is int and r["value"]>=n for r in by.get(k,[]))
    def allowlist(r):return len(r.get("users") or [])+len(r.get("groups") or [])
    checks={
        "private":repo.get("is_private") is True,
        "default_main":(repo.get("mainbranch") or {}).get("name")=="main",
        "direct_push_deny_all":exists("push") and all(allowlist(r)==0 for r in by["push"]),
        "force_rewrite_restricted":exists("force"),"deletion_restricted":exists("delete"),
        "merger_allowlist_configured":any(allowlist(r)>0 for r in by.get("restrict_merges",[])),
        "minimum_approvals_configured":enough("require_approvals_to_merge",1 if name==REPOS[0] else 2),
        "passing_build_configured":enough("require_passing_builds_to_merge",1),
        "tasks_completed_configured":exists("require_tasks_to_be_completed"),
        "changes_requested_block_configured":exists("require_no_changes_requested"),
        "reset_approvals_configured":exists("reset_pullrequest_approvals_on_change"),
        "enforce_merge_checks_rule_present":exists("enforce_merge_checks"),
    }
    return {"repository":name,"checks":checks,"exact_main_rule_count":len(main),"other_rules_requiring_review":len(rules)-len(main),
            "assessment":"Configuration snapshot only; no actual permission, reviewer identity, entitlement, tag or enforcement test. Review overlapping/project restrictions and perform sandbox tests."}

def request_json(opener,url,auth,prefix):
    if not safe_url(url,prefix):raise ValueError("Unexpected API URL; refusing credential forwarding")
    req=Request(url,headers={"Authorization":auth,"Accept":"application/json"},method="GET")
    with opener.open(req,timeout=20) as response:return json.load(response)

def fetch(workspace,email,token):
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,61}",workspace):raise ValueError("Invalid workspace slug")
    auth="Basic "+base64.b64encode(f"{email}:{token}".encode()).decode()
    opener=build_opener(NoRedirect)
    results=[]
    for name in REPOS:
        prefix=f"/2.0/repositories/{workspace}/{name}"
        repo=request_json(opener,"https://api.bitbucket.org"+prefix,auth,prefix)
        rules=[];route=prefix+"/branch-restrictions";url="https://api.bitbucket.org"+route+"?pagelen=100";seen=set()
        while url:
            if url in seen or len(seen)>=100:raise ValueError("Unexpected pagination loop")
            seen.add(url);page=request_json(opener,url,auth,route);rules.extend(page["values"]);url=page.get("next")
        results.append(summarize(name,repo,rules))
    return results

def main():
    p=argparse.ArgumentParser(description=__doc__)
    group=p.add_mutually_exclusive_group(required=True);group.add_argument("--workspace");group.add_argument("--fixture",type=Path)
    a=p.parse_args()
    try:
        if a.fixture:
            d=json.loads(a.fixture.read_text());results=[summarize(n,v["repository"],v["rules"]) for n,v in d.items()];mode="SYNTHETIC FIXTURE ONLY"
        else:
            if not sys_stdin_tty():raise ValueError("Use an interactive terminal for the token prompt")
            if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,61}",a.workspace):raise ValueError("Invalid workspace slug")
            email=input("Atlassian account email: ");token=getpass.getpass("Scoped, short-lived API token (not saved): ")
            if not email or not token:raise ValueError("Credentials required")
            results=fetch(a.workspace,email,token);mode="LIVE GET snapshot; manual verification required"
        print(json.dumps({"classification":mode,"repositories":results},indent=2))
    except HTTPError as e:p.exit(2,f"HTTP {e.code}: confirm sandbox workspace and required scopes; no secret printed\n")
    except (ValueError,KeyError,TypeError,URLError,OSError) as e:p.exit(2,f"Audit not completed: {type(e).__name__}; check inputs/network; no credentials saved\n")
def sys_stdin_tty():
    import sys
    return sys.stdin.isatty()
if __name__=="__main__":main()
