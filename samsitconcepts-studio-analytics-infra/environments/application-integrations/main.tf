terraform {
  required_version = ">= 1.12.2, < 2.0.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "= 6.14.0"
    }
  }
}
provider "aws" {
  region              = "us-east-1"
  profile             = var.aws_profile
  allowed_account_ids = [var.account]
  default_tags {
    tags = { Project = "SamsITConcepts-Studio-Analytics", Environment = "sandbox", Module = "08", Owner = var.owner }
  }
}
data "aws_caller_identity" "current" {}
data "aws_eks_cluster" "target" { name = var.cluster_name }
data "aws_iam_role" "api" { name = "${var.name_prefix}-m07-api" }
locals {
  cluster_arn = "arn:aws:eks:us-east-1:${var.account}:cluster/${var.cluster_name}"
  db_arn      = var.enable_migration ? "arn:aws:rds-db:us-east-1:${var.account}:dbuser:${var.cluster_resource_id}/studio_analytics_migrate" : null
  safe        = data.aws_caller_identity.current.account_id == var.account && data.aws_eks_cluster.target.arn == local.cluster_arn && try(data.aws_eks_cluster.target.tags["Environment"], "") == "sandbox" && try(data.aws_eks_cluster.target.tags["Project"], "") == "SamsITConcepts-Studio-Analytics" && try(data.aws_iam_role.api.tags["Environment"], "") == "sandbox" && try(data.aws_iam_role.api.tags["Project"], "") == "SamsITConcepts-Studio-Analytics"
  s3_statements = var.bucket_name == null ? [] : [
    { Sid = "CheckVersioning", Effect = "Allow", Action = ["s3:GetBucketVersioning"], Resource = ["arn:aws:s3:::${var.bucket_name}"] },
    { Sid = "SyntheticObjects", Effect = "Allow", Action = ["s3:PutObject", "s3:GetObjectVersion"], Resource = ["arn:aws:s3:::${var.bucket_name}/m08/dev/synthetic/*"] }
  ]
  bedrock_statements = var.bedrock_model_id == null ? [] : [
    { Sid = "ApprovedRegionalModel", Effect = "Allow", Action = ["bedrock:InvokeModel"], Resource = ["arn:aws:bedrock:us-east-1::foundation-model/${var.bedrock_model_id}"] }
  ]
  dbx_statements = length(var.databricks_secret_arns) == 0 ? [] : [
    { Sid = "ReadDatabricksSecrets", Effect = "Allow", Action = ["secretsmanager:GetSecretValue"], Resource = var.databricks_secret_arns, Condition = { StringEquals = { "secretsmanager:VersionStage" = "AWSCURRENT" } } }
  ]
  kms_statements = var.databricks_kms_key_arn == null ? [] : [
    { Sid = "DatabricksSecretKey", Effect = "Allow", Action = ["kms:Decrypt"], Resource = [var.databricks_kms_key_arn], Condition = { StringEquals = { "kms:ViaService" = "secretsmanager.us-east-1.amazonaws.com", "kms:EncryptionContext:SecretARN" = var.databricks_secret_arns } } }
  ]
  integration_statements = concat(local.s3_statements, local.bedrock_statements, local.dbx_statements, local.kms_statements)
}
resource "aws_iam_role" "migration" {
  count = var.enable_migration ? 1 : 0
  name  = "${var.name_prefix}-m08-migrate"
  assume_role_policy = jsonencode({
    Version = "2012-10-17", Statement = [{
      Effect    = "Allow", Principal = { Service = "pods.eks.amazonaws.com" }, Action = ["sts:AssumeRole", "sts:TagSession"],
      Condition = { StringEquals = { "aws:RequestTag/eks-cluster-arn" = local.cluster_arn, "aws:RequestTag/kubernetes-namespace" = "api-dev", "aws:RequestTag/kubernetes-service-account" = "studio-analytics-migrate" } }
    }]
  })
  lifecycle {
    precondition {
      condition     = local.safe
      error_message = "Only tagged sandbox cluster and M07 role permitted."
    }
  }
}
resource "aws_iam_role_policy" "migration" {
  count  = var.enable_migration ? 1 : 0
  name   = "m08-db-migration-only"
  role   = aws_iam_role.migration[0].id
  policy = jsonencode({ Version = "2012-10-17", Statement = [{ Effect = "Allow", Action = ["rds-db:connect"], Resource = [local.db_arn] }] })
}
resource "aws_eks_pod_identity_association" "migration" {
  count           = var.enable_migration ? 1 : 0
  cluster_name    = var.cluster_name
  namespace       = "api-dev"
  service_account = "studio-analytics-migrate"
  role_arn        = aws_iam_role.migration[0].arn
  depends_on      = [aws_iam_role_policy.migration]
}
resource "aws_iam_role_policy" "integrations" {
  count  = length(local.integration_statements) > 0 ? 1 : 0
  name   = "m08-bounded-integrations"
  role   = data.aws_iam_role.api.name
  policy = jsonencode({ Version = "2012-10-17", Statement = local.integration_statements })
  lifecycle {
    precondition {
      condition     = local.safe
      error_message = "M07 role and cluster ownership must be validated."
    }
  }
}
resource "aws_s3_bucket" "lab" {
  count         = var.bucket_name == null ? 0 : 1
  bucket        = var.bucket_name
  force_destroy = false
  lifecycle {
    precondition {
      condition     = local.safe
      error_message = "Only dedicated sandbox bucket permitted."
    }
  }
}
resource "aws_s3_bucket_public_access_block" "lab" {
  count                   = length(aws_s3_bucket.lab)
  bucket                  = aws_s3_bucket.lab[0].id
  block_public_acls       = true
  ignore_public_acls      = true
  block_public_policy     = true
  restrict_public_buckets = true
}
resource "aws_s3_bucket_ownership_controls" "lab" {
  count  = length(aws_s3_bucket.lab)
  bucket = aws_s3_bucket.lab[0].id
  rule { object_ownership = "BucketOwnerEnforced" }
}
resource "aws_s3_bucket_versioning" "lab" {
  count  = length(aws_s3_bucket.lab)
  bucket = aws_s3_bucket.lab[0].id
  versioning_configuration { status = "Enabled" }
}
resource "aws_s3_bucket_server_side_encryption_configuration" "lab" {
  count  = length(aws_s3_bucket.lab)
  bucket = aws_s3_bucket.lab[0].id
  rule {
    apply_server_side_encryption_by_default { sse_algorithm = "AES256" }
  }
}
resource "aws_s3_bucket_policy" "lab" {
  count  = length(aws_s3_bucket.lab)
  bucket = aws_s3_bucket.lab[0].id
  policy = jsonencode({ Version = "2012-10-17", Statement = [{
    Sid       = "DenyInsecureTransport", Effect = "Deny", Principal = "*", Action = "s3:*",
    Resource  = [aws_s3_bucket.lab[0].arn, "${aws_s3_bucket.lab[0].arn}/*"],
    Condition = { Bool = { "aws:SecureTransport" = "false" } }
  }] })
}
resource "aws_s3_bucket_lifecycle_configuration" "lab" {
  count      = length(aws_s3_bucket.lab)
  bucket     = aws_s3_bucket.lab[0].id
  depends_on = [aws_s3_bucket_versioning.lab]
  rule {
    id     = "ExpireSyntheticLabOnly"
    status = "Enabled"
    filter { prefix = "m08/dev/synthetic/" }
    expiration { days = 7 }
    noncurrent_version_expiration { noncurrent_days = 7 }
  }
}
output "migration_role_arn" { value = var.enable_migration ? aws_iam_role.migration[0].arn : null }
output "bucket_name" { value = var.bucket_name }
