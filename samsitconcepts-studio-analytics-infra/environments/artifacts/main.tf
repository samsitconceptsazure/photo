module "ecr" {
  source                  = "../../modules/ecr"
  name_prefix             = var.name_prefix
  encryption_type         = var.encryption_type
  kms_key_arn             = var.kms_key_arn
  untagged_retention_days = var.untagged_retention_days
  tags = {
    Project     = "SamsITConcepts-Studio-Analytics"
    Environment = "sandbox"
    Owner       = var.owner
  }
}
output "repository_names" {
  value = module.ecr.repository_names
}
output "repository_urls" {
  value = module.ecr.repository_urls
}
output "publisher_policy_arn" {
  value = module.ecr.publisher_policy_arn
}
output "puller_policy_arn" {
  value = module.ecr.puller_policy_arn
}
output "lifecycle_policy_json" {
  value = module.ecr.lifecycle_policy_json
}
