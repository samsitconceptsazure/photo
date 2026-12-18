terraform {
  required_providers {
    aws = { source = "hashicorp/aws", version = ">= 6.14.0" }
  }
}
variable "account_id" {
  type = string
  validation {
    condition     = can(regex("^[0-9]{12}$", var.account_id)) && var.account_id != "000000000000"
    error_message = "Approved sandbox account required."
  }
}
variable "name_prefix" {
  type = string
  validation {
    condition     = can(regex("^studio-analytics-[a-z0-9][a-z0-9-]{1,30}$", var.name_prefix))
    error_message = "Dedicated sandbox prefix required."
  }
}
variable "workspace_slug" {
  type = string
  validation {
    condition     = can(regex("^[a-z0-9][a-z0-9_-]{0,62}$", var.workspace_slug))
    error_message = "Use the exact Bitbucket workspace slug."
  }
}
variable "workspace_uuid" {
  type = string
  validation {
    condition     = can(regex("^\\{[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\\}$", var.workspace_uuid))
    error_message = "Use the exact workspace UUID with braces."
  }
}
variable "repository_uuid" {
  type = string
  validation {
    condition     = can(regex("^\\{[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\\}$", var.repository_uuid))
    error_message = "Use exact repository UUID with braces."
  }
}
variable "deployment_uuid" {
  type = string
  validation {
    condition     = can(regex("^\\{[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\\}$", var.deployment_uuid))
    error_message = "Use exact release deployment environment UUID with braces."
  }
}
variable "reuse_existing_provider" {
  type    = bool
  default = false
}
variable "signing_key_arn" {
  type = string
  validation {
    condition     = can(regex("^arn:aws:kms:us-east-1:[0-9]{12}:key/[0-9a-f-]+$", var.signing_key_arn))
    error_message = "Approved regional asymmetric KMS key ARN required."
  }
}
locals {
  condition_prefix = "api.bitbucket.org/2.0/workspaces/${var.workspace_slug}/pipelines-config/identity/oidc"
  issuer           = "https://${local.condition_prefix}"
  audience         = "ari:cloud:bitbucket::workspace/${trim(var.workspace_uuid, "{}")}"
  provider_arn     = "arn:aws:iam::${var.account_id}:oidc-provider/${local.condition_prefix}"
  publisher_arn    = "arn:aws:iam::${var.account_id}:policy/${var.name_prefix}-ecr-publish"
  repos            = [for c in ["frontend", "backend"] : "arn:aws:ecr:us-east-1:${var.account_id}:repository/${var.name_prefix}-${c}"]
}
resource "aws_iam_openid_connect_provider" "ci" {
  count          = var.reuse_existing_provider ? 0 : 1
  url            = local.issuer
  client_id_list = [local.audience]
  # IAM obtains the TLS thumbprint when omitted. Validate provider ownership first.
}
data "aws_iam_openid_connect_provider" "existing" {
  count = var.reuse_existing_provider ? 1 : 0
  arn   = local.provider_arn
}
locals {
  trust = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Federated = var.reuse_existing_provider ? data.aws_iam_openid_connect_provider.existing[0].arn : aws_iam_openid_connect_provider.ci[0].arn }
      Action    = "sts:AssumeRoleWithWebIdentity"
      Condition = {
        StringEquals = { ("${local.condition_prefix}:aud") = local.audience }
        StringLike   = { ("${local.condition_prefix}:sub") = "${var.repository_uuid}:${var.deployment_uuid}:*" }
      }
    }]
  })
}
resource "aws_iam_role" "ci" {
  name                 = "${var.name_prefix}-ci"
  assume_role_policy   = local.trust
  max_session_duration = 3600
  lifecycle {
    precondition {
      condition     = startswith(var.signing_key_arn, "arn:aws:kms:us-east-1:${var.account_id}:key/")
      error_message = "Signing key must be in approved sandbox account."
    }
    precondition {
      condition     = var.reuse_existing_provider ? contains(data.aws_iam_openid_connect_provider.existing[0].client_id_list, local.audience) : true
      error_message = "Existing provider must already allow exact audience; coordinate ownership."
    }
  }
}
resource "aws_iam_role_policy_attachment" "publisher" {
  role       = aws_iam_role.ci.name
  policy_arn = local.publisher_arn
}
resource "aws_iam_role_policy" "signature" {
  name = "scoped-oci-signature"
  role = aws_iam_role.ci.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      { Effect = "Allow", Action = ["kms:Sign", "kms:GetPublicKey", "kms:DescribeKey"], Resource = var.signing_key_arn },
      { Effect = "Allow", Action = ["ecr:GetDownloadUrlForLayer"], Resource = local.repos }
    ]
  })
}
output "role_arn" { value = aws_iam_role.ci.arn }
output "issuer" { value = local.issuer }
output "audience" { value = local.audience }
output "trust_policy" { value = local.trust }
