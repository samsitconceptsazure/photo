module "ci_oidc" {
  source                  = "../../modules/ci-oidc"
  account_id              = var.allowed_account_id
  name_prefix             = var.name_prefix
  workspace_slug          = var.workspace_slug
  workspace_uuid          = var.workspace_uuid
  repository_uuid         = var.repository_uuid
  deployment_uuid         = var.deployment_uuid
  reuse_existing_provider = var.reuse_existing_provider
  signing_key_arn         = var.signing_key_arn
}
output "role_arn" { value = module.ci_oidc.role_arn }
output "issuer" { value = module.ci_oidc.issuer }
output "audience" { value = module.ci_oidc.audience }
output "trust_policy" { value = module.ci_oidc.trust_policy }
