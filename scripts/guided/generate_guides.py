#!/usr/bin/env python3
"""Deterministically generate integrated guides from original 40-lab matrix.
Do not run during an active checkpoint session (tracked source change)."""
from pathlib import Path
import csv,json
from catalog import ROOT, spec, project, STAGES
from project_content import DATA
def main():
    with (ROOT/"docs/COVERAGE-MATRIX.csv").open() as f: rows=list(csv.DictReader(f))
    assert len(rows)==40 and len({x["Lab"] for x in rows})==40
    matrix=[]
    for n in range(1,11):
        s=spec(n);d=DATA[n];p=project(n);p.mkdir(exist_ok=True)
        labs=[row for row in rows if row["Module"]==f"M{n:02d}"]
        assert [int(x["Lab"].split("-")[1]) for x in labs]==s["labs"]
        pre="None; start from extracted original ZIP." if n==1 else f"Complete Project {n-1:02d} local checkpoint. For actual sandbox progression, complete its external acceptance and retain resource ownership/IDs privately."
        opt={1:" --install-deps",3:" --docker",8:" --postgres"}.get(n,"")
        cmd=f"./run-module.sh {n:02d}"
        intro=f"""# Project {n:02d} — {s['title']}
**Labs {'–'.join([f'{s["labs"][0]:02d}',f'{s["labs"][-1]:02d}'])} | Estimated {s['duration']} with prerequisites ready.** Actual hosted provisioning and approvals may extend this estimate.

## Goal and entry gate
{s['outcome']}. {pre}
Use the original three repository directories. Keep all existing files and resources; do not create new repositories per project. The final baseline contains all modules; the guided sequence activates/exercises capabilities cumulatively, not historical source branches. Local execution never performs cloud change, hosted Git push or Argo sync.

## Architecture
"""
        intro+="\n".join(f"![Proposed architecture](../../docs/diagrams/{x})" for x in s["diagrams"])
        intro+="\n\n## Continuous hands-on session\n"
        intro+=f"""1. Read the embedded lab checklist below and confirm access/ownership. See [master guide](../../GUIDED-IMPLEMENTATION.md).
2. From capstone root, plan:
   ```bash
   {cmd} --plan
   ```
3. Run the whole local sequence in one command:
   ```bash
   {cmd}
   ```
"""
        if opt:
            intro+=f"""   Optional explicit capability (choose at first run; same flag on retry):
   ```bash
   {cmd+opt}
   ```
"""
        intro+=f"""4. {d['local']}
5. Review private .guided-state/M{n:02d}/<run-id>/ logs, fixture files, lab-review.json and checkpoint.json. The six numbered scripts run individual stages and reject out-of-order use. They may be called from any directory; extra options are passed through. A failure stops further stages; rerun same command to resume.
6. Complete the sandbox console and CLI procedure below with approved access, using the exact linked original lab for detailed steps, safety checks, negative tests and cleanup. The runner deliberately does not execute these cloud/hosted operations. External check is not implied by a green local checkpoint.
7. Record approved external evidence references using external-review.example.json (copy outside Git), then record the learner/reviewer declaration. Chain to next module only after appropriate live acceptance. The declaration is not independent proof or permission to deploy.

## Embedded labs — one exercise, no reinitialization
| Lab | Business scenario | Implementation and test | Required evidence |
|---|---|---|---|
"""
        for row in labs:
            def m(x):return x.replace("|","\\|").replace("\n"," ")
            intro+=f"| [{row['Lab']} — {m(row['Title'])}](../../docs/labs/{row['Lab']}.md) | {m(row['Business scenario'])} | {m(row['Procedure / test'])} | {m(row['Expected evidence'])} |\n"
            matrix.append({**row,"Guided project":f"Project {n:02d}","Integrated guide":f"projects/{s['slug']}/README.md","Runner command":cmd,"External validation":"Required separately; no historical authoring result counted as learner proof"})
        intro+=f"""
## AWS / service console procedure
{d['console']}

## CLI procedure
Run the main local command above. Commands below are a separate operator workflow, not a batch script to run blindly. Set placeholders to independently authorized sandbox values. Inspect actual resource ownership before applying any change. Follow the linked original runbooks for all writes; never deploy preview/fictional artifacts.

```bash
{d['cli']}
```

## Positive and negative validation
- **Positive:** {d['positive']}
- **Negative:** {d['negative']}
- **Troubleshooting:** Inspect the failed stage log, verify tool and dependency versions, review [fault roadmap](../../docs/FAULT-ROADMAP.csv) and [troubleshooting guide](../../docs/TROUBLESHOOTING.md). Fix prerequisites without disabling gates; retry same command. Use --restart if reviewed source changed or an earlier checkpoint was replaced.

## Acceptance criteria
{d['accept']}

## Definition of Done
- All six local stages passed, checkpoint and hashed evidence retained; no unknown local failure.
- Every embedded lab reviewed against its original acceptance criteria and Definition of Done.
- External validation results recorded by responsible owners with redacted actual evidence, or explicitly pending; no local/simulation result relabeled as live.
- Reviewed changes, release evidence, cost and remediation/rollback decisions documented.
- Carry resources and code forward without reinitializing or resetting existing repositories.

## Cost estimate and cleanup
{d['cost']} Estimates are planning only; confirm current pricing and capacity with your approved account and [master cost document](../../docs/COST-ESTIMATION.md).

{d['cleanup']} The cleanup stage is non-destructive: it retains shared dependencies, logs, code, Git history, and cloud infrastructure. The original manuals and per-module cost guides define owner-controlled final cleanup.

## External reviewer checklist
"""
        for lab,g in zip(s["labs"],d["gates"]):
            intro+=f"- [ ] LAB-{lab:02d}: {g}.\n"
        intro+="\nSee original lab manuals and module runbook for precise acceptance and operation. All checkboxes start unchecked.\n"
        (p/"README.md").write_text(intro)
        data={"module":n,"scope":"isolated-sandbox","local_checkpoint_sha256":"REPLACE_WITH_ACTUAL_CHECKPOINT_SHA256","reviewer":"","approval_ref":"","labs":[{"lab":f"LAB-{i:02d}","status":"PENDING","evidence_ref":"","requirement":g} for i,g in zip(s["labs"],d["gates"])]}
        (p/"external-review.example.json").write_text(json.dumps(data,indent=2)+"\n")
        for idx,st in enumerate(STAGES):
            f=p/f"{idx:02d}-{st}.sh"
            f.write_text(f'''#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${{BASH_SOURCE[0]}}")/../.." && pwd)"
exec "$ROOT/run-module.sh" {n:02d} --stage {st} "$@"
''')
            f.chmod(0o755)
    with (ROOT/"docs/GUIDED-COVERAGE-TRACKER.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(matrix[0]));w.writeheader();w.writerows(matrix)
if __name__=="__main__":main()
