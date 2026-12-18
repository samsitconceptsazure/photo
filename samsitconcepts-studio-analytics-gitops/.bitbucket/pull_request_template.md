## Jira / change request
- Issue key:
- Purpose and scope:
- Risk / impacted environment:

## Validation
- [ ] Correct protected main destination; source branch and all commit subjects carry the issue key.
- [ ] Successful current-commit policy check and all required tests.
- [ ] No secrets, tokens, state or customer data committed.
- [ ] Review requested from independent authorized reviewers.
- [ ] All review tasks resolved; no unresolved changes requested.
- [ ] Documentation, release/rollback impact and evidence references recorded.

## Release or operational impact
- Release / image digests (if applicable):
- Validation evidence (no secret values):
- Rollback plan / database compatibility:
- Approvals required:

## GitOps change (mandatory for promotion/rollback)
- Target: DEV / QA / PROD simulation
- Previous GitOps revision, proposed release and source revision:
- Frontend image digest and backend image digest:
- Upstream validation evidence / change-ticket reference:
- Confirm only ONE environment release-lock changes in a promotion/rollback.
- Confirm simulation artifact mode is never deployed.
- PROD simulation requires two independent authorized reviews (release/technical and QA/security as applicable), compatibility check and a separate sync decision in a later module.
- If policy/CI/evidence files change, pause for platform and security review. Never use a PR template as proof of approval.
