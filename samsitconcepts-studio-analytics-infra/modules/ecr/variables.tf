variable "name_prefix" {
  description = "Dedicated sandbox repository prefix, unique in the account and region."
  type        = string
  validation {
    condition     = can(regex("^studio-analytics-[a-z0-9][a-z0-9-]{1,30}$", var.name_prefix))
    error_message = "Use a dedicated studio-analytics-<lab-suffix> prefix (minimum two suffix characters)."
  }
}
variable "tags" {
  type = map(string)
}
variable "encryption_type" {
  type    = string
  default = "AES256"
  validation {
    condition     = contains(["AES256", "KMS"], var.encryption_type)
    error_message = "Use AES256 or KMS."
  }
}
variable "kms_key_arn" {
  type     = string
  default  = null
  nullable = true
  validation {
    condition     = var.kms_key_arn == null ? true : can(regex("^arn:aws:kms:[a-z0-9-]+:[0-9]{12}:key/[a-zA-Z0-9-]+$", var.kms_key_arn))
    error_message = "Provide an existing, approved KMS key ARN, not an alias."
  }
}
variable "untagged_retention_days" {
  type    = number
  default = 14
  validation {
    condition     = var.untagged_retention_days >= 7 && var.untagged_retention_days <= 90 && floor(var.untagged_retention_days) == var.untagged_retention_days
    error_message = "Untagged retention must be an integer from 7 to 90 days."
  }
}
