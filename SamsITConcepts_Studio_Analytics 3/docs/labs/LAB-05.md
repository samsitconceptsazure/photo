# LAB 05 — Bitbucket Repository Organization
Module 02 · INF-05 · EP-02 / US-005 / TASK-005 (proposed)

## Objective and business scenario
Separate application source, deployment desired state and infrastructure ownership. Create three independent private repositories while retaining all M01 functionality. Skills: Git initialization, repository topology, Bitbucket access groups, SSH, ownership and bootstrap.

```mermaid
flowchart LR
 Developer --> App[Application repository]
 Platform --> GO[GitOps repository]
 CloudEngineer --> Infra[Infrastructure repository]
 App -. future verified digest proposal .-> GO
 Infra -. approved dependencies .-> GO
 GO -. future read-only .-> Argo[Argo CD]
```

Read ../REPOSITORY-DESIGN.md, ../ACCESS-MATRIX.md and ../module02/BRANCH-POLICY.md. App owns frontend, backend, Dockerfiles, lockfile, tests and CI. GitOps owns desired-state lock records, later manifests, overlays and Argo configuration. Infra owns Terraform scaffolds, approved state boundary and read-only discovery. Root capstone documentation lives outside all three, not a fourth repository.

## Prerequisites / permissions
Complete LAB01–04. Git 2.x with init -b, Python 3.12, Bash/Git Bash, OpenSSH, editor. Local needs no external credentials. For cloud, confirm training workspace owner and authorized repo admin, separate developers and reviewers. Never use production.

## Local CLI procedure
Extract ZIP into a new folder outside other Git repositories. From capstone root:

```bash
python3 scripts/bootstrap_repositories.py
python3 -m unittest discover -s tests -v
python3 scripts/bootstrap_repositories.py --apply
for repo in samsitconcepts-studio-analytics samsitconcepts-studio-analytics-gitops samsitconcepts-studio-analytics-infra; do
  git -C "$repo" rev-parse --show-toplevel
  git -C "$repo" symbolic-ref --short HEAD
  git -C "$repo" status --short
  git -C "$repo" add --dry-run .
done
```
Plan only by default; --apply creates independent main branches, leaves existing history intact, does not stage or commit. Repeat safely. Each root differs. Inspect candidates for secrets/state before adding.

## Bitbucket console (external)
Follow ../module02/BITBUCKET-SETUP.md §1–2. In approved workspace, Create → Repository; choose training project and create private, empty repos with exact directory names above. Select no auto README to avoid unrelated history. In repo/project/workspace settings grant separate least-privilege groups. Create a unique personal SSH key with passphrase; upload only public key under Personal settings → SSH keys. Verify authentic Bitbucket SSH fingerprint via official docs; ssh -T git@bitbucket.org. Never place tokens in URL, code or shell history.

## Local-to-remote CLI (optional real sandbox)
```bash
export WORKSPACE=YOUR_WORKSPACE_SLUG
python3 scripts/bootstrap_repositories.py --workspace "$WORKSPACE"
python3 scripts/bootstrap_repositories.py --workspace "$WORKSPACE" --apply
git -C samsitconcepts-studio-analytics remote -v
```
Replace slug locally and confirm remotes. For each repo check git ls-remote origin; if any refs exist, stop and clone/reconcile instead of overwriting. Set your authorized repo-local user.name/user.email if unset. Only initial empty-repository bootstrap may push main before restrictions:
```bash
cd samsitconcepts-studio-analytics
git status --short
git add --dry-run .
# After reviewing candidates for credentials/state:
git add .
git diff --cached --stat
git commit -m "SIA-5: bootstrap application repository"
git push -u origin main
git log -1 --format='%H %s'
cd ..
```
Repeat for GitOps/infra with distinct messages. SIA-5 is fictional; use your actual issue. Protect main in LAB06 before further writes.

## Positive/negative validation
| Test | Expected |
|---|---|
| T05-01 dry run | no .git created |
| T05-02 apply twice | three independent roots, unchanged origins |
| T05-03 mismatched origin | refused, no overwrite |
| T05-04 nested parent Git fixture | refused |
| T05-05 ignore patterns | secrets/state/dependency directories not staged |
| T05-06 actual repo privacy/access | approved sandbox evidence pending |

Offline integration exercise:
```bash
python3 scripts/demo_module02.py --out evidence/my-module02-demo
```
This creates/deletes disposable local bare remotes, not Bitbucket. Evidence: governance-unit-tests.txt, local-git-demo.txt, demo-run/demo-audit.json in evidence/module02. Capture real settings/permissions and initial SHA separately; redact private URLs/account details and never capture tokens.

## Troubleshooting
Wrong repo root: inspect rev-parse, extract elsewhere; don't delete an existing .git. Permission denied (publickey): check agent, key, account and approved host fingerprints. Remote non-fast-forward: inspect existing history, never force push. Missing main: authorized initial bootstrap then protection.

## Acceptance criteria and Definition of Done
Three distinct histories, ownership/access matrix and no nested root, separate privacy/permission settings and no secrets. Local unit tests pass; actual Bitbucket DoD needs owner-confirmed remote setup. Review evidence, document gaps and cleanup. Local costs $0 AWS; Bitbucket seats/minutes depend on plan. Do not delete real repos.
Interview: Why split repos? Independent ownership and least privilege reduce blast radius; a Git remote URL is only local metadata until connected to authorized repository.
