terraform {
  required_version = ">= 1.12.2, < 2.0.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "= 6.14.0"
    }
  }
  # Dedicated local state for a single-user disposable lab only.
  # Do not commit state; approved shared remote backend is a separate LAB40 task.
}
provider "aws" {
  region              = var.region
  profile             = var.aws_profile
  allowed_account_ids = [var.allowed_account_id]
  default_tags {
    tags = {
      Project     = "SamsITConcepts-Studio-Analytics"
      Environment = "sandbox"
      ManagedBy   = "Terraform"
      Module      = "04"
      Owner       = var.owner
    }
  }
}
