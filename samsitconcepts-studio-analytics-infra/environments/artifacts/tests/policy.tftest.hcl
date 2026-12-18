# Terraform mocked provider, no AWS requests and no infrastructure changes.
mock_provider "aws" {}
variables {
  allowed_account_id = "111111111111" # fictional mock identifier
  aws_profile        = "fixture"
  owner              = "Offline Test"
  name_prefix        = "studio-analytics-fixture"
}
run "two_repositories_policy" {
  command = plan
  assert {
    condition = (
      output.repository_names.frontend == "studio-analytics-fixture-frontend" &&
      output.repository_names.backend == "studio-analytics-fixture-backend"
    )
    error_message = "Separate frontend/backend repositories required."
  }
  assert {
    condition = (
      length(jsondecode(output.lifecycle_policy_json).rules) == 1 &&
      jsondecode(output.lifecycle_policy_json).rules[0].selection.tagStatus == "untagged" &&
      jsondecode(output.lifecycle_policy_json).rules[0].selection.countNumber == 14 &&
      jsondecode(output.lifecycle_policy_json).rules[0].action.type == "expire"
    )
    error_message = "Lifecycle must expire only untagged images after 14 days."
  }
}
run "placeholder_account_denied" {
  command = plan
  variables {
    allowed_account_id = "000000000000"
  }
  expect_failures = [var.allowed_account_id]
}
run "wrong_region_denied" {
  command = plan
  variables {
    region = "us-west-2"
  }
  expect_failures = [var.region]
}
