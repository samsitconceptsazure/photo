# Infrastructure repository scaffold
No Terraform apply in milestone 01. Discovery helper is read-only and refuses cloud calls unless an explicit named sandbox profile and account match. Planned structure: bootstrap/ for encrypted versioned remote state, modules/ for network, EKS, ECR, CI OIDC, Aurora, security, config and monitoring, environments/ for isolated states. Never adopt shared or production resources absent approval/import. Modules are implemented in later labs.

## Module 02
Module 02 adds source PR validation, a PR template and proposed CI governance pipeline; no Terraform plan/apply is executed. See docs/REPOSITORY-GOVERNANCE.md.
