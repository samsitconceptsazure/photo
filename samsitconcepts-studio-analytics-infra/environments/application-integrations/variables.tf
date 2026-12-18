variable "aws_profile" { type = string }
variable "account" {
  type = string
  validation {
    condition     = can(regex("^[0-9]{12}$", var.account)) && var.account != "000000000000"
    error_message = "Explicit sandbox account ID required."
  }
}
variable "owner" { type = string }
variable "name_prefix" {
  type = string
  validation {
    condition     = can(regex("^studio-analytics-[a-z0-9-]{2,35}$", var.name_prefix))
    error_message = "Dedicated project prefix required."
  }
}
variable "cluster_name" { type = string }
variable "enable_migration" {
  type    = bool
  default = false
}
variable "cluster_resource_id" {
  type    = string
  default = null
  validation {
    condition     = var.enable_migration ? can(regex("^cluster-[A-Z0-9]+$", var.cluster_resource_id)) : var.cluster_resource_id == null
    error_message = "Provide the exact Aurora resource ID only when migration enabled."
  }
}
variable "bucket_name" {
  type    = string
  default = null
  validation {
    condition     = var.bucket_name == null ? true : can(regex("^studio-analytics-[a-z0-9-]{3,45}$", var.bucket_name))
    error_message = "Dedicated named lab bucket only."
  }
}
variable "bedrock_model_id" {
  type    = string
  default = null
  validation {
    condition     = var.bedrock_model_id == null ? true : can(regex("^[a-z0-9][a-z0-9-]*\\.[a-z0-9][a-z0-9._:-]{1,150}$", var.bedrock_model_id))
    error_message = "Explicit regional foundation model ID only."
  }
}
variable "databricks_secret_arns" {
  type    = list(string)
  default = []
  validation {
    condition     = length(var.databricks_secret_arns) == 0 || (length(var.databricks_secret_arns) == 2 && length(distinct(var.databricks_secret_arns)) == 2 && alltrue([for a in var.databricks_secret_arns : can(regex("^arn:aws:secretsmanager:us-east-1:${var.account}:secret:studio-analytics/[a-z0-9-]+/dev/databricks-(sql|ai)-[A-Za-z0-9]{6}$", a))]) && length([for a in var.databricks_secret_arns : a if can(regex("/dev/databricks-sql-", a))]) == 1)
    error_message = "Two exact same-account SQL/AI secrets or none."
  }
}
variable "databricks_kms_key_arn" {
  type    = string
  default = null
  validation {
    condition     = var.databricks_kms_key_arn == null ? true : (length(var.databricks_secret_arns) == 2 && can(regex("^arn:aws:kms:us-east-1:${var.account}:key/[a-z0-9-]+$", var.databricks_kms_key_arn)))
    error_message = "Exact secret encryption key and secrets required."
  }
}
