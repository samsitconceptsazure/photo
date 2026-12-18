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
  allowed_account_ids = [var.allowed_account_id]
  default_tags {
    tags = { Project = "SamsITConcepts-Studio-Analytics", Environment = "sandbox", Module = "07", Owner = var.owner }
  }
}
data "aws_caller_identity" "current" {}
data "aws_eks_cluster" "target" {
  name = var.cluster_name
}
locals {
  account              = var.allowed_account_id
  expected_cluster_arn = "arn:aws:eks:us-east-1:${local.account}:cluster/${var.cluster_name}"
  parameter_arn        = "arn:aws:ssm:us-east-1:${local.account}:parameter${var.parameter_name}"
  db_user_arn          = "arn:aws:rds-db:us-east-1:${local.account}:dbuser:${var.cluster_resource_id}/studio_analytics_app"
  key_statements = concat(
    var.secret_kms_key_arn == null ? [] : [{
      Sid       = "SecretKey", Effect = "Allow", Action = ["kms:Decrypt"], Resource = [var.secret_kms_key_arn],
      Condition = { StringEquals = { "kms:ViaService" = "secretsmanager.us-east-1.amazonaws.com", "kms:EncryptionContext:SecretARN" = var.authz_secret_arn } }
    }],
    var.parameter_kms_key_arn == null ? [] : [{
      Sid       = "ParameterKey", Effect = "Allow", Action = ["kms:Decrypt"], Resource = [var.parameter_kms_key_arn],
      Condition = { StringEquals = { "kms:ViaService" = "ssm.us-east-1.amazonaws.com", "kms:EncryptionContext:PARAMETER_ARN" = local.parameter_arn } }
    }]
  )
}
resource "aws_iam_role" "api" {
  name = "${var.name_prefix}-m07-api"
  assume_role_policy = jsonencode({
    Version = "2012-10-17", Statement = [{
      Sid       = "PodIdentityOnly", Effect = "Allow",
      Principal = { Service = "pods.eks.amazonaws.com" },
      Action    = ["sts:AssumeRole", "sts:TagSession"],
      Condition = { StringEquals = {
        "aws:RequestTag/eks-cluster-arn"            = local.expected_cluster_arn,
        "aws:RequestTag/kubernetes-namespace"       = "api-dev",
        "aws:RequestTag/kubernetes-service-account" = "studio-analytics-api"
      } }
    }]
  })
  lifecycle {
    precondition {
      condition     = data.aws_caller_identity.current.account_id == local.account && data.aws_eks_cluster.target.arn == local.expected_cluster_arn && try(data.aws_eks_cluster.target.tags["Environment"], "") == "sandbox" && try(data.aws_eks_cluster.target.tags["Project"], "") == "SamsITConcepts-Studio-Analytics"
      error_message = "Only explicitly owned, tagged sandbox cluster may be used."
    }
  }
}
resource "aws_iam_role_policy" "api" {
  name = "m07-runtime-read"
  role = aws_iam_role.api.id
  policy = jsonencode({
    Version = "2012-10-17", Statement = concat([
      { Sid = "ReadAuthorizationAllowlist", Effect = "Allow", Action = ["secretsmanager:GetSecretValue"], Resource = [var.authz_secret_arn], Condition = { StringEquals = { "secretsmanager:VersionStage" = "AWSCURRENT" } } },
      { Sid = "ReadRuntimeParameter", Effect = "Allow", Action = ["ssm:GetParameter"], Resource = [local.parameter_arn] },
      { Sid = "ConnectOnlyAppUser", Effect = "Allow", Action = ["rds-db:connect"], Resource = [local.db_user_arn] }
    ], local.key_statements)
  })
}
resource "aws_eks_pod_identity_association" "api" {
  cluster_name    = var.cluster_name
  namespace       = "api-dev"
  service_account = "studio-analytics-api"
  role_arn        = aws_iam_role.api.arn
  depends_on      = [aws_iam_role_policy.api]
}
output "api_role_arn" {
  value = aws_iam_role.api.arn
}
output "association_id" {
  value = aws_eks_pod_identity_association.api.association_id
}
output "db_user_arn" {
  value = local.db_user_arn
}
