# Module 06 live operator runbook — not executed
**Dedicated sandbox only.** Never run these procedures on Studio Intelligence or any shared company cluster. PROD in this capstone is isolated production simulation. Start with DEV; leave QA/PROD disabled until real prior-stage evidence. Existing shared resources are not to be recreated or modified.

## A. Prerequisites and scope
Required: named AWS SSO profile, approved account/region us-east-1, EKS cluster and Linux amd64 node capacity, platform owner, private routing and CNI enforcement, CoreDNS, metrics API, node role ECR pull scope, reviewed GitOps repository and protected main, verified M04 signatures and actual security scans, reviewed current Argo CD >=3.2 supporting revision-override authorization, approved tools versions/images. Reference schema validation used Argo v3.2.0 CRDs; install current supported patched approved release, not the reference version blindly. Docker/registry, CLI, and cluster access are external. Use separate role for CMP build/push versus Bitbucket CI, separate Kubernetes controller identity and runtime SA.

From root, set approved inputs in shell; use dedicated kubeconfig and explicit context. Run LAB17 first, then:

    export AWS_PROFILE="studio-lab-sso" AWS_REGION=us-east-1
    export KUBECONFIG="$(mktemp -t studio-argocd-kubeconfig.XXXXXX)"
    aws sso login --profile "$AWS_PROFILE"
    aws eks update-kubeconfig --name "$SANDBOX_CLUSTER" --profile "$AWS_PROFILE" --region us-east-1 --alias studio-lab-dev --kubeconfig "$KUBECONFIG"
    CTX=studio-lab-dev
    python3 samsitconcepts-studio-analytics-infra/scripts/verify_eks_sandbox.py --profile "$AWS_PROFILE" --account "$SANDBOX_ACCOUNT" --cluster "$SANDBOX_CLUSTER" --context "$CTX"
    python3 samsitconcepts-studio-analytics-infra/scripts/verify_argocd_scope.py --profile "$AWS_PROFILE" --account "$SANDBOX_ACCOUNT" --cluster "$SANDBOX_CLUSTER" --context "$CTX" --environments dev

Read-only scope checks do not prove ownership; owner must inspect all workloads, RBAC, storage and node/network settings. Do not label a preexisting shared namespace to bypass check. QA/PROD require explicit environment scope and owner review with --environments dev qa prod; do not run if these names already belong to anyone else.

## B. Argo install (dedicated instance)
Platform reviews upstream release manifest from official Argo CD release (https://github.com/argoproj/argo-cd/releases), checks version/checksum/provenance, scans its images, reviews CRD, ClusterRoles, ServiceAccounts, Secrets and NetworkPolicies; follow official install docs. Do not install if there is any existing unrelated Argo instance or resources. Use an approved manifest saved locally, no external public service. Verify status prior to any action. Example only for new dedicated namespace:

    kubectl --context "$CTX" get namespace argocd --ignore-not-found
    # Only if not present and explicitly approved:
    kubectl --context "$CTX" create namespace argocd
    kubectl --context "$CTX" label namespace argocd studio-analytics/platform=dedicated-argocd
    # Review approved local manifest and its cluster permission impact first
    kubectl --context "$CTX" diff -n argocd -f "$APPROVED_ARGO_INSTALL_YAML"
    kubectl --context "$CTX" apply -n argocd -f "$APPROVED_ARGO_INSTALL_YAML"
    kubectl --context "$CTX" -n argocd rollout status deploy/argocd-repo-server --timeout=300s
    kubectl --context "$CTX" -n argocd get pods,svc,deploy,statefulset,sa
    kubectl --context "$CTX" get crd applications.argoproj.io appprojects.argoproj.io

Review stock controller service account, ClusterRoleBindings and repo-server RBAC; AppProject restriction does not remove broad controller rights. Use dedicated instance; platform designs scoped destination credentials/namespace RBAC, verifies controller can manage intended kinds and not unrelated resources (including cluster-scoped mutation), limits Kubernetes access to Argo objects and evidence PVC. If restriction would break installation, escalate to owner and document rather than weaken access. Use approved OIDC/SSO and trusted TLS certificate, disable default admin after verified break-glass route and group provisioning according to organizational policy. Never expose demo Argo server publicly. For initial authorized local setup via private endpoint:

    kubectl --context "$CTX" -n argocd port-forward --address 127.0.0.1 svc/argocd-server 8443:443

Visit https://127.0.0.1:8443 or approved hostname matching verified TLS; use secure login and trust configuration, do not use --insecure or print secrets. CLI login per chosen authentication setup. Console Settings > Repositories (read-only repo), Projects and User Info for groups. Restrict repository token to read and secret management to admin.

## C. Build trusted CMP image
Keep independent reviewed GitOps/application revisions, PyYAML hash lock, approved local Kustomize and Cosign linux/amd64 binaries verified against trusted upstream checksums. Select approved digest-pinned Python 3.12 slim base; CMP image is a separate infrastructure artifact, not one of two application images. Do not trust a checksum obtained solely from the same untrusted bytes; independently check the release source. From GitOps repo:

    python3 scripts/prepare_cmp_context.py --app-repo "$TRUSTED_APP_CHECKOUT" --out "$TRUSTED_CONTEXT" --kustomize "$KUSTOMIZE_BIN" --cosign "$COSIGN_BIN" --kustomize-sha256 "$KUSTOMIZE_APPROVED_SHA256" --cosign-sha256 "$COSIGN_APPROVED_SHA256"
    docker build --platform linux/amd64 --build-arg PYTHON_BASE="$APPROVED_PYTHON_BASE_DIGEST_REF" -t "$CMP_LOCAL_TAG" "$TRUSTED_CONTEXT"

Scan with approved Trivy policy; create SBOM with Syft and sign using approved separate platform signing policy. No build executed in our workspace. Existing LAB11 uses separate frontend/backend ECR repos; CMP requires approved extra repo <ECR_PREFIX>-cmp. In AWS Console ECR > Private registry > Repositories > Create repository, confirm account/region, immutable tags, encryption, scanning and retention; use approved central Terraform/service owner rather than recreate. CLI example only for explicitly authorized new repo, after checking absence:

    aws ecr describe-repositories --repository-names "$ECR_PREFIX-cmp" --region us-east-1 --profile "$AWS_PROFILE"
    # If genuinely absent and approved; don't treat arbitrary CLI error as absence:
    aws ecr create-repository --repository-name "$ECR_PREFIX-cmp" --image-tag-mutability IMMUTABLE --encryption-configuration encryptionType=AES256 --image-scanning-configuration scanOnPush=true --profile "$AWS_PROFILE" --region us-east-1
    aws ecr get-login-password --region us-east-1 --profile "$AWS_PROFILE" | docker login --username AWS --password-stdin "$SANDBOX_ACCOUNT.dkr.ecr.us-east-1.amazonaws.com"
    docker tag "$CMP_LOCAL_TAG" "$CMP_REPO:$CMP_RELEASE_TAG"
    docker push "$CMP_REPO:$CMP_RELEASE_TAG"
    aws ecr describe-images --repository-name "$ECR_PREFIX-cmp" --image-ids imageTag="$CMP_RELEASE_TAG" --query 'imageDetails[0].imageDigest' --output text --profile "$AWS_PROFILE" --region us-east-1

Use verified digest in CMP_IMAGE, verify actual OCI signature, scan and review, grant node pull only approved CMP repo. Retain active/rollback digests; no blanket deletes or wildcards. Review threat model: this sidecar runs inside repo-server pod/network/identity; don't mount Git creds, token or shared repo-server tmp; network isolation must preserve required Argo control-plane communication and Git access by repo-server. Kustomize only sees baked tree; CMP never executes checkout scripts. Image upgrades/config changes require approved new CMP image + coordinated Git config PR. Freeze promotions during incompatible changes; old config fails comparison instead of emitting untrusted state.

## D. Trusted evidence and approvals
Use approved pre-provisioned private encrypted storage mounted read-only as PVC in argocd namespace, with separate writer/custodian identity. No hostPath, no public bucket, no private signing key or raw secret scans. If using multiple repo-server replicas choose storage/access mode supporting all mounts; test UID 999 read rights, no write access and cache/refresh behavior. Storage provisioner and ACL/backup depend on platform. Do not create anonymous write access or mount evidence into application workloads.

Evidence root layout:
    releases/<SHA256 of canonical release JSON>/release.json
    releases/<same>/security-envelope.json
    releases/<same>/security-envelope.sig
    releases/<same>/signing-public.pem
    releases/<same>/<all files bound by signed M04 envelope>
    approvals/qa.json
    approvals/prod.json
    approvals/dev.json (rollback only)

Custodian verifies original M04 trusted verifier and OCI image signatures independently before copying full sanitized original evidence set into named directory; calculate identifier:
    python3 -c 'import json,hashlib,sys; r=json.load(open(sys.argv[1])); print(hashlib.sha256(json.dumps(r,sort_keys=True,separators=(",",":")).encode()).hexdigest())' "$EVIDENCE_DIR/release.json"

Use verified public signing key SHA256 in external policy. Draft from approved exact lock and baked context; independently check upstream tests and role approval. Only trusted write custodian may change current approval; use atomic file replacement and retain previous decisions separately, audit each actor. Approval fields are not signed themselves. Protect source of approvals with RBAC, two-person process, retention/audit, ticket and release window. Only one current approval per environment. A revoked approval cannot erase already deployed state; pause sync, clear/review comparison via hard refresh, terminate active operation if authorized, assess recovery. Signatures on envelope are verified locally; actual OCI signatures/digest existence are separately checked at artifact acceptance; plugin has no ECR registry credential.

## E. Generate and review admin resources
Copy argocd/examples/policy.json.example to a secure local policy file, fill approved sandbox account, exact ECR prefix, key hash and enabled_environments ["dev"]. Verify content against external trust. Set repo HTTPS URL without credentials, signed CMP digest, PVC name and real separate groups. From GitOps:

    python3 scripts/argocd_admin_bundle.py --repo-url "$GITOPS_URL" --cmp-image "$CMP_IMAGE" --evidence-pvc "$EVIDENCE_PVC" --observer-group "$OBSERVER_GROUP" --operator-group "$RELEASE_GROUP" --policy "$TRUSTED_POLICY_FILE" --environments dev --out "$ADMIN_OUT"

Generated PVC is NOT created by tool. Files contain only nonsecret settings; module outputs templates, no actual account IDs. Check platform-prerequisites.yaml (namespaces, hook SAs/policies); projects.yaml, application-dev.yaml; studio-cmp-policy.yaml; repo-server-patch.json. Ensure Argo repo-server existing volumes var-files/plugins, CMP server binary /var/run/argocd/argocd-cmp-server and sidecar plugin location. Confirm installed version supports application.sync.requireOverridePrivilegeForRevisionSync. If not supported, restrict sync to trusted admin rather than grant revision overrides. Manual sync permission may allow selective sync/prune; only trusted operators following change controls. Restrict role:studio-noaccess default and review policy.csv/default inherited grants; verify SSO group claims. No operator override or update rights. Separate platform namespace preconditions from app resources.

Reference CRD validation on approved local schemas:
    python3 scripts/validate_argocd_crds.py --application-crd "$APPROVED_APP_CRD" --project-crd "$APPROVED_PROJECT_CRD" "$ADMIN_OUT/projects.yaml" "$ADMIN_OUT/application-dev.yaml"

After explicit approval, dry-run namespace docs separately if namespaces do not yet exist (dry-run won't persist namespace). Platform creates approved namespaces first; then review dry-run and diff for remaining bootstrap/config/projects. Do not change shared settings. Sample commands after prerequisites:
    kubectl --context "$CTX" apply --dry-run=server -f "$ADMIN_OUT/platform-prerequisites.yaml"
    kubectl --context "$CTX" diff -f "$ADMIN_OUT/platform-prerequisites.yaml"
    kubectl --context "$CTX" apply -f "$ADMIN_OUT/platform-prerequisites.yaml"
    kubectl --context "$CTX" -n argocd apply --dry-run=server -f "$ADMIN_OUT/studio-cmp-policy.yaml"
    kubectl --context "$CTX" -n argocd apply -f "$ADMIN_OUT/studio-cmp-policy.yaml"
    kubectl --context "$CTX" -n argocd patch cm argocd-cm --type merge --patch-file "$ADMIN_OUT/argocd-cm-patch.json"
    kubectl --context "$CTX" -n argocd patch cm argocd-rbac-cm --type merge --patch-file "$ADMIN_OUT/argocd-rbac-cm-patch.json"
    kubectl --context "$CTX" -n argocd patch deploy argocd-repo-server --type strategic --patch-file "$ADMIN_OUT/repo-server-patch.json" --dry-run=server -o yaml
    # Only following review of dry-run, volumes, PVC mode, deployment capacity:
    kubectl --context "$CTX" -n argocd patch deploy argocd-repo-server --type strategic --patch-file "$ADMIN_OUT/repo-server-patch.json"
    kubectl --context "$CTX" -n argocd rollout status deploy/argocd-repo-server --timeout=300s
    kubectl --context "$CTX" -n argocd logs deploy/argocd-repo-server -c studio-lock-cmp --tail=50
    kubectl --context "$CTX" -n argocd apply --dry-run=server -f "$ADMIN_OUT/projects.yaml"
    kubectl --context "$CTX" -n argocd apply -f "$ADMIN_OUT/projects.yaml"
    # Confirm read-only repo connected, group boundaries and approved release ready first:
    kubectl --context "$CTX" -n argocd apply --dry-run=server -f "$ADMIN_OUT/application-dev.yaml"
    kubectl --context "$CTX" -n argocd apply -f "$ADMIN_OUT/application-dev.yaml"

First DEV creation with initialized verified lock may immediately auto-sync. Do not create Application until owner authorizes that. Review existing module05 resource ownership to avoid shared resource conflict (no force or adoption without change approval). No QA/PROD until scope policy & projects explicitly approved. Re-generate bundle into fresh directory for enabled envs and apply changes only after reviewing diffs. Real policy validation and role test: as observer, sync/update denied; release operator QA/PROD sync permitted only exact project, override/update denied, kube API mutation denied; validate as actual roles, not just YAML. Controller must own deployment API access, not pipeline.

## F. Troubleshooting
Render error/uninitialized lock: expected until approved artifact, confirm evidence path/full directory and fingerprints, correct config hash and plugin identity. CMP sidecar not found: verify rollout, plugin name version, mounts and permissions. Timeout: inspect repo-server/controller/CMP logs; increase approved exec/server timeouts only if necessary. OutOfSync: review source hash, live diff, HPA exclusions. Permission denied: review AppProject and actual RBAC, never expand to unrestricted. Job fails: inspect failed hook logs and operation phase; halt promotion. ImagePullBackOff: check node role, ECR digest retention, private egress. No public demo ingress; follow LAB22–24. Never print credentials or raw private data in logs.
