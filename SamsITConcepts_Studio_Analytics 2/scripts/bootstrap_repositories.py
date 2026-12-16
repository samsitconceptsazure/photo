#!/usr/bin/env python3
"""Initialize three independent repositories, without contacting a remote."""
import argparse
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPOS = ("samsitconcepts-studio-analytics", "samsitconcepts-studio-analytics-gitops", "samsitconcepts-studio-analytics-infra")

def git(path, *args, check=True):
    return subprocess.run(["git","-C",str(path),*args], text=True, capture_output=True, check=check)

def setup(root, workspace=None, apply=False):
    if workspace is not None and not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,61}", workspace):
        raise ValueError("Workspace must be an explicit Bitbucket workspace slug")
    # Validate all targets before making any changes.
    plan = []
    for name in REPOS:
        folder = root / name
        if not folder.is_dir():
            raise ValueError(f"Missing repository directory: {name}")
        if folder.is_symlink() or folder.resolve().parent != root.resolve():
            raise ValueError(f"Unexpected target: {name}")
        top = git(folder,"rev-parse","--show-toplevel",check=False)
        exists = top.returncode == 0
        if exists and Path(top.stdout.strip()).resolve() != folder.resolve():
            raise ValueError(f"{name}: nested inside another repository; extract outside it")
        if not exists and (folder/".git").exists():
            raise ValueError(f"{name}: invalid existing .git; investigate")
        origin = None
        if exists:
            result = git(folder,"config","--get","remote.origin.url",check=False)
            origin = result.stdout.strip() if result.returncode == 0 else None
        expected = f"git@bitbucket.org:{workspace}/{name}.git" if workspace else None
        if expected and origin and origin != expected:
            raise ValueError(f"{name}: existing origin differs; will not overwrite")
        plan.append((folder, exists, origin, expected))
    for folder, exists, origin, expected in plan:
        print(f"{folder.name}: {'preserve existing Git history' if exists else 'initialize main'}; {'configure declared SSH origin' if expected and not origin else 'origin unchanged'}")
        if apply:
            if not exists:
                git(folder,"init","-b","main")
            if expected and not origin:
                git(folder,"remote","add","origin",expected)
    print("Applied locally. No commits, pushes or remote connections performed." if apply else "Plan only; use --apply to initialize locally.")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--workspace", help="optional sandbox workspace slug; configures origin only")
    p.add_argument("--apply",action="store_true")
    a=p.parse_args()
    try: setup(ROOT,a.workspace,a.apply)
    except (ValueError,subprocess.CalledProcessError) as ex: p.exit(2,f"ERROR: {ex}\n")
if __name__=="__main__": main()
