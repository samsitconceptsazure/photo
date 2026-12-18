# Fictional plan fixtures only; never apply real infrastructure.
mock_provider "aws" {
  mock_resource "aws_iam_openid_connect_provider" {
    defaults = {
      arn = "arn:aws:iam::111111111111:oidc-provider/api.bitbucket.org/2.0/workspaces/fixture/pipelines-config/identity/oidc"
    }
  }
  mock_resource "aws_iam_role" {
    defaults = {
      arn = "arn:aws:iam::111111111111:role/studio-analytics-fixture-ci"
    }
  }
}
variables {
  allowed_account_id = "111111111111"
  aws_profile        = "fixture-sandbox"
  owner              = "Fixture"
  name_prefix        = "studio-analytics-fixture"
  workspace_slug     = "fixture"
  workspace_uuid     = "{11111111-1111-1111-1111-111111111111}"
  repository_uuid    = "{22222222-2222-2222-2222-222222222222}"
  deployment_uuid    = "{33333333-3333-3333-3333-333333333333}"
  signing_key_arn    = "arn:aws:kms:us-east-1:111111111111:key/aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa"
}
run "scoped_trust" {
  command = apply
  assert {
    condition     = output.audience == "ari:cloud:bitbucket::workspace/11111111-1111-1111-1111-111111111111"
    error_message = "Exact audience mismatch."
  }
  assert {
    condition     = jsondecode(output.trust_policy).Statement[0].Condition.StringLike["api.bitbucket.org/2.0/workspaces/fixture/pipelines-config/identity/oidc:sub"] == "{22222222-2222-2222-2222-222222222222}:{33333333-3333-3333-3333-333333333333}:*"
    error_message = "Trust must restrict repository and deployment UUID."
  }
}
