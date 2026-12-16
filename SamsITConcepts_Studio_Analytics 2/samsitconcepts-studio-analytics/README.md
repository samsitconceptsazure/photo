# Application repository — phase 01
Local-only read-only pilot. The API exposes synthetic data and probes; Next.js renders a server-side dashboard. Frontend npm lockfile, installation, typecheck, production build and local HTTP smoke were verified; Docker builds remain unverified. Commit the generated lockfile in LAB 09 and use npm ci. No authentication, database, CI release pipeline or external integrations yet. Do not publish this pilot to the internet. See capstone QUICKSTART and future roadmap.

## Module 02
Module 02 adds VERSION, Jira-keyed PR validation, an annotated-tag release contract, release JSON/env generation and a proposed Bitbucket PR/main governance pipeline. See docs/BRANCHING.md and docs/RELEASE-VERSIONING.md. Actual build/push and OIDC are later modules.
