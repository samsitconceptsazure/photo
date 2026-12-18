# Fictional values; mock provider only. Does not authenticate or deploy to AWS.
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
}
variables {
  aws_profile         = "fictional"
  owner               = "fictional"
  allowed_account_id  = "111111111111"
  name_prefix         = "studio-analytics-fixture"
  cluster_name        = "studio-analytics-fixture"
  authz_secret_arn    = "arn:aws:secretsmanager:us-east-1:111111111111:secret:studio-analytics/fixture/dev/authz-AbCd12"
  parameter_name      = "/studio-analytics/fixture/dev/runtime"
  cluster_resource_id = "cluster-FICTIONAL01"
}
run "scoped_association" {
  command = plan
  assert {
    condition     = aws_eks_pod_identity_association.api.namespace == "api-dev" && aws_eks_pod_identity_association.api.service_account == "studio-analytics-api"
    error_message = "Association must be API DEV only."
  }
  assert {
    condition     = jsondecode(aws_iam_role.api.assume_role_policy).Statement[0].Principal.Service == "pods.eks.amazonaws.com"
    error_message = "Use only EKS Pod Identity principal."
  }
  assert {
    condition     = length(jsondecode(aws_iam_role_policy.api.policy).Statement) == 3
    error_message = "Default policy must have three scoped permissions only."
  }
}
run "wrong_secret_account" {
  command = plan
  variables {
    authz_secret_arn = "arn:aws:secretsmanager:us-east-1:222222222222:secret:studio-analytics/fixture/dev/authz-AbCd12"
  }
  expect_failures = [var.authz_secret_arn]
}
