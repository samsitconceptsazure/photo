variable "aws_profile" {
  type = string
}
variable "owner" {
  type = string
}
variable "allowed_account_id" {
  type = string
  validation {
    condition     = can(regex("^[0-9]{12}$", var.allowed_account_id)) && var.allowed_account_id != "000000000000"
    error_message = "Enter verified sandbox account ID."
  }
}
variable "name_prefix" {
  type = string
  validation {
    condition     = can(regex("^studio-analytics-[a-z0-9-]{1,32}$", var.name_prefix))
    error_message = "Use the dedicated lab name prefix."
  }
}
variable "cluster_name" {
  type = string
  validation {
    condition     = can(regex("^studio-analytics-[a-z0-9-]+$", var.cluster_name))
    error_message = "Use only a dedicated studio-analytics sandbox cluster."
  }
}
variable "authz_secret_arn" {
  type = string
  validation {
    condition     = can(regex("^arn:aws:secretsmanager:us-east-1:${var.allowed_account_id}:secret:studio-analytics/[a-z0-9-]+/dev/authz-[A-Za-z0-9]{6}$", var.authz_secret_arn))
    error_message = "Exact same-account DEV secret ARN required."
  }
}
variable "parameter_name" {
  type = string
  validation {
    condition     = can(regex("^/studio-analytics/[a-z0-9-]+/dev/runtime$", var.parameter_name))
    error_message = "Exact lab DEV parameter name required."
  }
}
variable "cluster_resource_id" {
  type = string
  validation {
    condition     = can(regex("^cluster-[A-Z0-9]+$", var.cluster_resource_id))
    error_message = "Use the Aurora DbClusterResourceId, not cluster identifier."
  }
}
variable "secret_kms_key_arn" {
  type    = string
  default = null
  validation {
    condition     = var.secret_kms_key_arn == null ? true : can(regex("^arn:aws:kms:us-east-1:${var.allowed_account_id}:key/[a-zA-Z0-9-]+$", var.secret_kms_key_arn))
    error_message = "Use exact same-account KMS key ARN or null for AWS-managed key."
  }
}
variable "parameter_kms_key_arn" {
  type    = string
  default = null
  validation {
    condition     = var.parameter_kms_key_arn == null ? true : can(regex("^arn:aws:kms:us-east-1:${var.allowed_account_id}:key/[a-zA-Z0-9-]+$", var.parameter_kms_key_arn))
    error_message = "Use exact same-account KMS key ARN or null for AWS-managed key."
  }
}
