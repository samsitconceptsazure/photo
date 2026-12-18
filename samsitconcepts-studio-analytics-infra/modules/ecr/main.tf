locals {
  components = toset(["frontend", "backend"])
  lifecycle_policy = jsonencode({
    rules = [{
      rulePriority = 1
      description  = "Expire untagged images only; never auto-expire tagged releases"
      selection = {
        tagStatus   = "untagged"
        countType   = "sinceImagePushed"
        countUnit   = "days"
        countNumber = var.untagged_retention_days
      }
      action = { type = "expire" }
    }]
  })
}

resource "aws_ecr_repository" "artifact" {
  for_each             = local.components
  name                 = "${var.name_prefix}-${each.key}"
  image_tag_mutability = "IMMUTABLE"
  force_delete         = false
  encryption_configuration {
    encryption_type = var.encryption_type
    kms_key         = var.kms_key_arn
  }
  image_scanning_configuration {
    scan_on_push = true
  }
  tags = merge(var.tags, { Component = each.key })
  lifecycle {
    precondition {
      condition     = var.encryption_type == "KMS" ? var.kms_key_arn != null : var.kms_key_arn == null
      error_message = "KMS requires an approved key ARN; AES256 must not specify one."
    }
  }
}
resource "aws_ecr_lifecycle_policy" "artifact" {
  for_each   = aws_ecr_repository.artifact
  repository = each.value.name
  policy     = local.lifecycle_policy
}

# Identity policies only: never attach to arbitrary roles, and never create static keys.
# Module 04 provides separate Bitbucket OIDC trust; image pull identity is not Pod Identity.
locals {
  publish_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid      = "RegistryAuthenticationAndScanConfigRead"
        Effect   = "Allow"
        Action   = ["ecr:GetAuthorizationToken", "ecr:GetRegistryScanningConfiguration"]
        Resource = "*"
      },
      {
        Sid    = "PublishToApprovedReposOnly"
        Effect = "Allow"
        Action = [
          "ecr:BatchCheckLayerAvailability", "ecr:BatchGetImage", "ecr:CompleteLayerUpload",
          "ecr:InitiateLayerUpload", "ecr:PutImage", "ecr:UploadLayerPart",
          "ecr:DescribeRepositories", "ecr:DescribeImages", "ecr:DescribeImageScanFindings",
          "ecr:GetLifecyclePolicy", "ecr:ListImages", "ecr:ListTagsForResource"
        ]
        Resource = [for r in aws_ecr_repository.artifact : r.arn]
      }
    ]
  })
  pull_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid      = "RegistryAuthentication"
        Effect   = "Allow"
        Action   = ["ecr:GetAuthorizationToken"]
        Resource = "*"
      },
      {
        Sid      = "PullFromApprovedReposOnly"
        Effect   = "Allow"
        Action   = ["ecr:BatchCheckLayerAvailability", "ecr:BatchGetImage", "ecr:GetDownloadUrlForLayer"]
        Resource = [for r in aws_ecr_repository.artifact : r.arn]
      }
    ]
  })
}
resource "aws_iam_policy" "publish" {
  name        = "${var.name_prefix}-ecr-publish"
  description = "Publish and inspect image artifacts in the two approved training repositories"
  policy      = local.publish_policy
  tags        = var.tags
}
resource "aws_iam_policy" "pull" {
  name        = "${var.name_prefix}-ecr-pull"
  description = "Pull-only image identity policy for approved runtime execution identities"
  policy      = local.pull_policy
  tags        = var.tags
}
