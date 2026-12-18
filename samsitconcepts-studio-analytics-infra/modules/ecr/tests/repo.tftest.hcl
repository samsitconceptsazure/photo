mock_provider "aws" {}
variables {
  name_prefix = "studio-analytics-fixture"
  tags        = { Environment = "sandbox" }
}
run "secure_repo" {
  command = plan
  assert {
    condition     = alltrue([for r in aws_ecr_repository.artifact : r.image_tag_mutability == "IMMUTABLE" && r.force_delete == false && one(r.encryption_configuration).encryption_type == "AES256" && one(r.image_scanning_configuration).scan_on_push])
    error_message = "Immutable tags, encrypted images, on-push scans, safe deletion required."
  }
}
run "bad_prefix" {
  command = plan
  variables { name_prefix = "production" }
  expect_failures = [var.name_prefix]
}
run "bad_retention" {
  command = plan
  variables { untagged_retention_days = 0 }
  expect_failures = [var.untagged_retention_days]
}
