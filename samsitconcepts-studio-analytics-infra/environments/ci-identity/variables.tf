variable "allowed_account_id" {
  description = "Explicitly approved, isolated sandbox AWS account ID; never production."
  type        = string
  validation {
    condition     = can(regex("^[0-9]{12}$", var.allowed_account_id)) && var.allowed_account_id != "000000000000"
    error_message = "Enter your real approved sandbox account ID, not a placeholder."
  }
}
variable "aws_profile" {
  description = "Named AWS CLI profile using SSO/short-lived credentials; no keys in state or Git."
  type        = string
  validation {
    condition     = trimspace(var.aws_profile) != "" && var.aws_profile != "default"
    error_message = "Use an explicit non-default sandbox profile."
  }
}
variable "region" {
  type    = string
  default = "us-east-1"
  validation {
    condition     = var.region == "us-east-1"
    error_message = "LAB11 is intentionally scoped to us-east-1."
  }
}
variable "owner" {
  description = "Non-sensitive owner/team label."
  type        = string
  validation {
    condition     = can(regex("^[A-Za-z0-9 _.-]{2,40}$", var.owner))
    error_message = "Use a short non-sensitive owner label."
  }
}
variable "name_prefix" {
  type    = string
  default = "studio-analytics-lab"
}
variable "workspace_slug" { type = string }
variable "workspace_uuid" { type = string }
variable "repository_uuid" { type = string }
variable "deployment_uuid" { type = string }
variable "reuse_existing_provider" {
  type    = bool
  default = false
}
variable "signing_key_arn" { type = string }
