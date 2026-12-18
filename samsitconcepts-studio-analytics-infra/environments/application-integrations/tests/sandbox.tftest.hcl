# Fictional values only; mock provider, no AWS calls.
mock_provider "aws" {
  mock_data "aws_caller_identity" {
    defaults = { account_id = "111111111111" }
  }
  mock_data "aws_eks_cluster" {
    defaults = {
      arn  = "arn:aws:eks:us-east-1:111111111111:cluster/studio-analytics-fixture"
      tags = { Environment = "sandbox", Project = "SamsITConcepts-Studio-Analytics" }
    }
  }
  mock_data "aws_iam_role" {
    defaults = {
      name = "studio-analytics-fixture-m07-api"
      tags = { Environment = "sandbox", Project = "SamsITConcepts-Studio-Analytics" }
    }
  }
}
variables {
  aws_profile  = "fictional"
  account      = "111111111111"
  owner        = "fixture"
  name_prefix  = "studio-analytics-fixture"
  cluster_name = "studio-analytics-fixture"
}
run "off_by_default" {
  command = plan
  assert {
    condition     = length(aws_s3_bucket.lab) == 0 && length(aws_iam_role.migration) == 0 && length(aws_iam_role_policy.integrations) == 0
    error_message = "Default must not provision resources."
  }
}
run "reject_wildcard_model" {
  command = plan
  variables { bedrock_model_id = "*" }
  expect_failures = [var.bedrock_model_id]
}
