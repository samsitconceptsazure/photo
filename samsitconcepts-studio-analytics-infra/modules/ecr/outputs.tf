output "repository_names" {
  value = { for c, r in aws_ecr_repository.artifact : c => r.name }
}
output "repository_urls" {
  value = { for c, r in aws_ecr_repository.artifact : c => r.repository_url }
}
output "repository_arns" {
  value = { for c, r in aws_ecr_repository.artifact : c => r.arn }
}
output "publisher_policy_arn" {
  value = aws_iam_policy.publish.arn
}
output "puller_policy_arn" {
  value = aws_iam_policy.pull.arn
}
output "lifecycle_policy_json" {
  value = local.lifecycle_policy
}
