variable "allowed_account_id" {
  type = string
  validation {
    condition     = can(regex("^[0-9]{12}$", var.allowed_account_id)) && var.allowed_account_id != "000000000000"
    error_message = "Set independently approved sandbox account."
  }
}
variable "name_prefix" {
  type = string
  validation {
    condition     = can(regex("^studio-analytics-[a-z0-9-]{2,30}$", var.name_prefix))
    error_message = "Use a unique lab-only prefix."
  }
}
variable "kms_key_arn" {
  type = string
  validation {
    condition     = can(regex("^arn:aws:kms:us-east-1:[0-9]{12}:key/[a-zA-Z0-9-]+$", var.kms_key_arn))
    error_message = "Use approved regional customer-managed key; validate service key policies."
  }
}
variable "cluster_name" {
  type        = string
  description = "Existing approved sandbox cluster name; Container Insights separately enabled."
}
variable "alb_dimension" {
  type        = string
  description = "Existing approved ALB ARN suffix, app/name/id."
}
variable "target_group_dimension" {
  type        = string
  description = "Approved UI target group ARN suffix, targetgroup/name/id."
}
variable "db_instance_identifier" {
  type        = string
  description = "Existing approved Aurora DB instance identifier."
}
variable "nat_gateway_id" {
  type        = string
  description = "Existing approved NAT gateway identifier."
}
variable "s3_bucket" {
  type        = string
  description = "Existing approved synthetic-data bucket; daily storage metrics."
}
variable "error_threshold" {
  type        = number
  description = "Illustrative 5xx/forward failures per 5 minutes; tune after observing baseline."
  default     = 5
}
variable "latency_ms_threshold" {
  type        = number
  description = "Illustrative p95 latency in ms; tune after observing baseline."
  default     = 1500
}
