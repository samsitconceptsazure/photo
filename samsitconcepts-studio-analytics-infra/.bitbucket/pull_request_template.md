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

## Infrastructure impact
- [ ] No existing production resources changed.
- [ ] Ownership and Terraform state boundary confirmed.
- [ ] No .tfstate, .tfplan, private vars or secrets committed.
- Plan/apply not part of module 02; future infrastructure execution requires a separately approved workflow.
