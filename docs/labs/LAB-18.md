# LAB 18 — Kubernetes Networking and Application Request Flow
**Module 05 • INF-18 • EP-05/US-018/TASK-018**

## Flow
Current real enterprise conceptual path: Browser resolves Route 53 → existing HTTPS ALB (ACM/WAF) → UI target port 3000 → server-side Next.js internal FastAPI service via cluster DNS → port 8000. PROD namespace DNS studio-analytics-api.api.svc.cluster.local (validate cluster DNS suffix); DEV/QA use api-dev/api-qa. DNS resolution is separate from request traffic. In this capstone demo only server allowlisted /dashboard, /version, /health/ready are forwarded; future /api and /auth handling follows authenticated design and is not implemented. Aurora private network and S3/Bedrock/Databricks regional/external API egress are future scope; documented NAT egress is not opened by default now.

## Implementation
NetworkPolicies in base/frontend and base/backend; env patches restrict exact namespace names plus workload selector in same peer entry (AND). Both namespaces deny ingress and egress by default, DNS egress for application pods TCP/UDP 53 to kube-system CoreDNS with label k8s-app=kube-dns, UI only to API TCP 8000; API only receives from matching UI. No app egress to internet or AWS service by default. No network address or service endpoint invented. Default DEV permits approved same-namespace smoke identity to port 3000; smoke egress needs temporary explicit policy. QA/PROD remove temporary smoke allowance.
CNI must enforce NetworkPolicy; Kubernetes policies are additive; other broad policies can defeat isolation. Namespace and pod labels are not strong identity against writers who can create spoofed labels: enforce RBAC/admission and restricted namespace ownership. Check EKS VPC CNI support, version, node type and enforcement mode; standard mode can allow before rules are programmed, strict mode needs platform review including DNS. NodeLocal DNS, eBPF, security groups, source NAT and ALB IP-target paths require specific validation. No cluster-wide policy changes by this lab. TLS user to ALB is existing concept; ALB→UI and UI→API app HTTP are not end-to-end TLS. Review mTLS/encryption requirements later.

## Positive test, approved DEV with app running
```bash
kubectl --context "$CTX" -n ui-dev get networkpolicy
kubectl --context "$CTX" -n api-dev describe networkpolicy api-from-ui
kubectl --context "$CTX" -n ui-dev exec deploy/studio-analytics-ui -- node -e 'fetch("http://studio-analytics-api.api-dev.svc.cluster.local:8000/health/ready",{signal:AbortSignal.timeout(3000)}).then(async r=>{console.log(r.status,await r.text());if(!r.ok)process.exit(1)}).catch(()=>process.exit(1))'
kubectl --context "$CTX" -n api-dev get endpointslice -l kubernetes.io/service-name=studio-analytics-api
```
Expected HTTP 200 via internal DNS, only ready API endpoint(s). Browser loopback UI dashboard displays synthetic data. Validate no backend public ingress or service:
```bash
kubectl --context "$CTX" -n api-dev get svc,ingress
kubectl --context "$CTX" -n api-dev get svc studio-analytics-api -o jsonpath='{.spec.type}{"\n"}'
```
Expected ClusterIP, no ingress; no external IP. No public Internet probing.

## Negative network test
1. Only in approved isolated DEV, copy examples/smoke/client.yaml.example to private temp file. Replace with security-reviewed digest-pinned non-root probe image containing shell/curl, approved for AMD64. Review the two temporary policies in examples/smoke and apply reviewed copies plus client pod only to ui-dev, preserving existing workloads.
2. Exec probe curl with short timeout to UI service DNS: `curl --fail --connect-timeout 3 --max-time 5 http://studio-analytics-ui.ui-dev.svc.cluster.local:3000/health/ready`. Must succeed after client-egress policy.
3. Exec same client to API direct: `curl --fail --connect-timeout 3 --max-time 5 http://studio-analytics-api.api-dev.svc.cluster.local:8000/health/ready`. Must be denied. Temporarily apply reviewed api-denied-egress policy, which permits initiating API egress but backend ingress must still deny this client (after policy convergence). Check DNS resolution separately; do not mistake DNS failure for policy denial. With actual working UI→API positive test and healthy API, client direct blocked is meaningful.
4. Negative cross-environment: if separately approved QA exists, exact UI pod from DEV cannot access api-qa. Do not deploy QA solely for test here. Remove temporary probe, egress and denial-test policies; recheck only approved policies.
5. Document times, namespace, source/dest selector, output/exit code, actual CNI enforcement and policy convergence. If unexpected access, stop demo, isolate and investigate other policies, CNI and label spoofing. No claim of security from static YAML alone.

## Acceptance & DoD
Static positive/negative policy mutation tests and namespace-specific selectors verified. Live DoD requires application-scoped allowed and denied paths, no backend exposure, reviewed SG/NAT/endpoint/DNS and TLS decisions; actual CNI enforcement evidence.
