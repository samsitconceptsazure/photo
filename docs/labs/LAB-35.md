# LAB 35 — Production deployment execution and smoke testing
**EP-09 / US-035 / TASK-035** • Platform, SRE, Release Manager • Suggested 3 hours plus observation window.

![Full sync](../diagrams/module09-release.png)

## Hands-on
1. Complete all prior validation and M09 approval, target sandbox only. In Argo UI review current protected revision; sync whole app only through approved operator. CLI in [runbook sections 4–6](../module09/OPERATOR-RUNBOOK.md).
2. Observe PreSync time gate, prior metadata or approved migration, API wave then UI wave, Kubernetes readiness, PostSync. Capture logs before hooks deleted. Verify no unapproved schema operations. Rolling update old → mixed → new with maxSurge 1/maxUnavailable 0; HPA and actual capacity can affect availability. Do not claim guaranteed zero downtime.
3. Watch pod/RS statuses, confirm all updated/available/ready, Argo successful exact Git revision, imageID/digest for both independently built images, frontend/cluster-private API and services. Run read-only deployment verifier from explicit sandbox context with loopback port-forward. It does not sync or print raw credentials.
4. ALB target health/HTTPS verification, Google OIDC test via approved browser, read-only critical integration smoke (no S3 writes or paid model calls unless separately approved). SRE review actual AppELB metrics, errors, latency and logs. Run release_decision.py on independently reviewed real observation, explicit thresholds. HEALTHY_CANDIDATE needs Release Manager sign-off.
5. Negative: local HTTP version mismatch and dependency outage; synthetic stale generation, old/unready or wrong-image pods, unexpected ingress, incomplete metric/missing traffic and threshold breaches. Recovery if any significant failure. No fault injection on real prod.

## Acceptance criteria
Full authorized sync at expected revision, exact running digests and health, backend remains private; ALB/TLS/auth/integration monitoring verified, defined observation and valid evidence; missing measurements blocked. No destructive smoke.
## Definition of Done
Actual controlled deployment timeline, old/new available capacity evidence, ALB and application tests, monitoring window, release owner confirmed or recovery incident. Secure QA/PROD not currently configured; local checks only.
