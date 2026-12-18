# 10 integrated projects — master implementation guide
This program extends the exact Module 10 final cumulative capstone. All 40 original lab manuals, three repositories, prior code, locks, tests, Terraform roots, security policies, diagrams, trackers and evidence remain. The guided runner is an additional layer; it is not a fourth Git repository. The final source includes all capabilities from the start, and projects exercise them in dependency order. It does not roll source backward to historical module releases.

## Choose a learning path
- **Local continuous session (default):** six stages, actual local command execution, synthetic tests/fixtures clearly labeled, private hashed checkpoint. No AWS, Bitbucket, Google, Jira or Databricks mutation. Run each project separately and resume after failures.
- **Guided sandbox:** complete local stages, then follow the project's console and CLI operator sections and original labs with dedicated approved accounts. Obtain ownership, billing, scope, state and release approvals. Execute real steps in the approved console/CLI, attach redacted external evidence, and record an external review declaration. This mode deliberately does not automate infrastructure mutation or deployment across accounts. A local checkpoint cannot certify any live gate.
- **Optional actual local services:** Project 03 --docker uses a local Unix Docker context and unique local image tags. Project 08 --postgres runs the existing disposable non-root PostgreSQL test. Neither is executed by default. A missing tool blocks that requested option. Actual CI mandatory gates remain in original repositories.

## Prepare once
Use a clean extracted directory, outside any parent Git repository, with Linux amd64 CPython 3.12 (the package locks target this platform), Node.js 22, npm, Bash and Git. On macOS/ARM use approved Linux amd64 VM/workstation or equivalent tested environment. On Windows use approved WSL2 Linux; validate lock architecture. Install approved, checksum-verified Kustomize, Cosign, kubeconform, Conftest from Project 05 onward. Approve toolchain and dependency provenance, network sources, scanner policy and licensing before install. See docs/PREREQUISITES.md and module04/TOOLCHAIN.md. Install the pinned PyYAML into the runner interpreter if needed using the GitOps requirements-render.lock; for example in a dedicated runner venv, pip install --only-binary=:all: --require-hashes -r samsitconcepts-studio-analytics-gitops/requirements-render.lock, then set GUIDED_RUNNER_PYTHON to that interpreter. Do not weaken lock files.

The first project can install the approved dependency locks itself:
```bash
./run-module.sh 01 --plan
./run-module.sh 01 --install-deps
./run-module.sh --status
```
Without --install-deps, preinstall the locked backend environment at .guided-state/venv and run npm ci under the frontend, or set GUIDED_BACKEND_PYTHON to an approved prebuilt CPython 3.12 lock environment. The runner checks package versions and pip/npm consistency, not provenance of reused packages; use fresh verified dependency installation for learner trust. --install-deps explicitly authorizes package installation via your configured approved package sources. The script never downloads tool binaries. Dependencies are reused across modules; source and Git history are preserved.

Then run sequentially:
```bash
./run-module.sh 02
./run-module.sh 03     # OR --docker first time, if local daemon explicitly approved
./run-module.sh 04
./run-module.sh 05
./run-module.sh 06
./run-module.sh 07
./run-module.sh 08     # OR --postgres first time, when approved server binaries available
./run-module.sh 09
./run-module.sh 10
./run-module.sh --status
```

Do not run all 10 unattended if learning: inspect each project and finish applicable sandbox gates before the next actual cloud step. Local mode can proceed despite external gaps, but hosted/production readiness cannot. Approximate total hands-on time 23–33 hours if accounts, toolchain and approvals are ready; real provisioning/learning can take longer.

## Six stages and checkpoints
Each project supplies individual 00-preflight.sh through 05-cleanup.sh wrappers. They invoke exactly the same runner as --stage and must be executed in order. Example:
```bash
projects/Project_01_Foundation/00-preflight.sh
projects/Project_01_Foundation/01-setup.sh --install-deps
projects/Project_01_Foundation/02-implement.sh
projects/Project_01_Foundation/03-validate.sh
projects/Project_01_Foundation/04-evidence.sh
projects/Project_01_Foundation/05-cleanup.sh
```
The runner uses private .guided-state/MNN/<run-id>/ directories and exclusive lock. It fails closed for missing prior check, incomplete stage, tampered evidence, corrupt state, stale predecessor or changed tracked source during a run. Retrying resumes first unfinished stage; successful phases not repeated. For optional --docker/--postgres, pass the same flag to every stage for that project. Use --restart after source changes or if previous checkpoint is replaced; prior attempts retained and dependent chain invalidated. No automatic state deletion or cloud destroy. --status is read-only for existing records, --plan does not need dependencies. A failed stage log may have partial actions; review before retry. If interrupted, check known owned local processes and lock owner before manually removing a truly stale runner.lock.

Checkpoint hashes bind the run ID, module, predecessor, source fingerprint, and actual evidence file hashes. This catches accidental changes and stale downstream records, not a malicious local administrator; not a cryptographic approval authority. Completed checkpoint describes the tested revision, not arbitrary future source. Intentional later source changes require relevant regression tests and a new reviewed release. Added untracked files are not included in fixed baseline fingerprint; review Git diff and source state before release. No deployment trusts these checkpoint files.

## Record external review (manual evidence)
Use the project external-review.example.json as a private template. Fill actual checkpoint SHA-256 printed by runner (or sha256sum on that checkpoint), reviewer/approval reference, each lab status REVIEWED and a redacted private evidence reference (e.g. approved change ticket). Do not include resource credentials, tokens, logs with user data, real customer prompts or DB master passwords. No simulated claims.
```bash
./run-module.sh 01 --record-external /private/path/m01-reviewed.json
```
Record successive external declarations only after earlier declarations. This validates structure and checkpoint linkage; it does not verify identities, cloud results or ticket authenticity. Output is classified LEARNER_ATTESTED_EXTERNAL_REVIEW_NOT_INDEPENDENTLY_VERIFIED. For actual production authorization use original release assurance and independently reviewed evidence, not this declaration.

## Shared resource lifecycle and boundary
| Project | Add or reuse | Do not recreate |
|---|---|---|
| 01 | Synthetic app/dependencies and documented approved account | existing VPC, EKS, ALB, WAF, ACM, DB |
| 02 | Three original private repos | source history or GitOps main |
| 03 | Scoped ECR repos and unique immutable pair | existing repo/tag/digest |
| 04 | CI OIDC role, approved scanners and pipelines | ECR, existing protected branch/identity |
| 05 | One dedicated sandbox EKS cluster/approved reuse, DEV/QA/PROD-simulation overlays | company/shared clusters/networks |
| 06 | Dedicated Argo CMP and review evidence | EKS/ECR/GitOps history; no CI direct EKS |
| 07 | Scoped DEV workload role, secret references, secure access | node/pipeline identities/shared keys |
| 08 | Approved synthetic Aurora migration, S3/Bedrock and Databricks integrations | existing data foundations; no blind schema rollback |
| 09 | Approved release, exact retained digest/recovery evidence | image rebuild across environments |
| 10 | Scoped monitoring/state/alerts, Jira plan and handover | shared state resources or production ALB/WAF |

Before every actual write, confirm explicit AWS named sandbox account/profile, us-east-1, ownership tags, resource names, state backend, reviewer, budget and change window. Existing production architecture is reference only. DEV/QA/PROD are training labels; actual secure QA/PROD is an unconfigured external design gate. No local unauthenticated service may be exposed publicly. Backend remains private. Never use fixture image references or preview manifests for live deployment. No real secrets in Git or evidence. Cloud operators follow original module runbooks (including scope guards, saved Terraform plan SHA and signed GitOps gates); do not skip or replace them with local runner status.

## Cleanup and billing
The stage named cleanup finishes only the local session and preserves resources and evidence. Optional Docker Compose smoke cleans only its uniquely named disposable project; build tags remain for review. For terminal cloud cleanup after Project 10, owner prepares a separate approved reverse-dependency plan, removes only expressly owned resources and validates billing. Retain ECR artifacts, logs, state versioning and backups required for recovery. No automatic terraform destroy, kubectl delete, registry prune or repo deletion. For incremental cost assumptions use docs/COST-ESTIMATION.md and original cost guides; actual pricing depends on usage, region and approved account.

## Evidence and complete curriculum
- docs/GUIDED-COVERAGE-TRACKER.csv retains every original row, mapping each to its new project and manual. All status/evidence columns reflect original historical authoring validation, not your live results.
- Each project guide embeds all assigned labs and exact manual links. Original detailed lab/console/CLI runbooks are authoritative for cloud operations.
- evidence/guided/ contains validation of the newly added runner; prior evidence is retained unchanged. Generated learner state is not distributed.
- docs/DELIVERY-TRACKER.xlsx remains the original 170-item planning workbook. docs/FAULT-ROADMAP.csv contains potential faults, not real incidents. Engineering KPIs remain unmeasured absent actual event data.
