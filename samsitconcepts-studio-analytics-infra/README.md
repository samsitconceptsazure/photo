# Infrastructure repository scaffold
No Terraform apply in milestone 01. Discovery helper is read-only and refuses cloud calls unless an explicit named sandbox profile and account match. Planned structure: bootstrap/ for encrypted versioned remote state, modules/ for network, EKS, ECR, CI OIDC, Aurora, security, config and monitoring, environments/ for isolated states. Never adopt shared or production resources absent approval/import. Modules are implemented in later labs.

## Module 02
Module 02 adds source PR validation, a PR template and proposed CI governance pipeline; no Terraform plan/apply is executed. See docs/REPOSITORY-GOVERNANCE.md.

## Module 03
Module 03 adds modules/ecr and environments/artifacts dedicated local-state sandbox stack. It creates no other infrastructure and attaches no policies automatically. Review capstone docs/module03/ECR-RUNBOOK.md. Actual provider validation and sandbox plan/apply required.

## Module 04
See cumulative docs/labs/LAB-12.md through LAB-15.md and docs/module04/README.md for the new scanner, CI identity or GitOps policy responsibilities. No cloud resources are created by default.


## Module 06
Read-only scripts/verify_argocd_scope.py extends M05 scope check. Actual Argo instance/storage/IAM and ECR CMP repo provisioning require approved owner; do not recreate production resources.

## Module 09
No new Terraform resources. environments/application-integrations/sql/lab33-isolated-crud.sql is an authorized DBA-only disposable PostgreSQL transaction test. Never grant application write permissions for this exercise. See cumulative docs/module09 recovery runbook.

## Module 10
The dedicated environments/observability root provisions only proposed monitoring resources. Use the protected plan-review procedure in capstone docs/module10/INFRASTRUCTURE-CICD.md; CI validation is separate from apply. No existing infrastructure ownership is changed. Apply remains an explicitly authorized operator action.
