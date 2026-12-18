terraform {
  required_version = ">= 1.12.2, < 2.0.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "= 6.14.0"
    }
  }
  backend "s3" {}
}
provider "aws" {
  region              = "us-east-1"
  allowed_account_ids = [var.allowed_account_id]
  default_tags {
    tags = { Project = "SamsITConcepts-Studio-Analytics", Environment = "sandbox", ManagedBy = "Terraform", Module = "10" }
  }
}
