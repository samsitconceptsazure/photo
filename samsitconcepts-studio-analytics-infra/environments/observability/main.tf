resource "aws_cloudwatch_log_group" "application" {
  name              = "/studio-analytics/${var.name_prefix}/application"
  retention_in_days = 14
  kms_key_id        = var.kms_key_arn
}
resource "aws_sns_topic" "alerts" {
  name              = "${var.name_prefix}-observability"
  kms_master_key_id = var.kms_key_arn
}
resource "aws_cloudwatch_metric_alarm" "request_errors" {
  for_each            = toset(["frontend", "backend"])
  alarm_name          = "${var.name_prefix}-${each.key}-errors"
  namespace           = "StudioAnalytics"
  metric_name         = "RequestErrors"
  dimensions          = { Environment = "dev", Service = each.key }
  statistic           = "Sum"
  period              = 300
  evaluation_periods  = 2
  datapoints_to_alarm = 2
  threshold           = var.error_threshold
  comparison_operator = "GreaterThanOrEqualToThreshold"
  treat_missing_data  = "missing"
  alarm_actions       = [aws_sns_topic.alerts.arn]
  ok_actions          = [aws_sns_topic.alerts.arn]
}
resource "aws_cloudwatch_metric_alarm" "latency" {
  for_each                              = toset(["frontend", "backend"])
  alarm_name                            = "${var.name_prefix}-${each.key}-p95"
  namespace                             = "StudioAnalytics"
  metric_name                           = "RequestLatencyMs"
  dimensions                            = { Environment = "dev", Service = each.key }
  extended_statistic                    = "p95"
  period                                = 300
  evaluation_periods                    = 2
  threshold                             = var.latency_ms_threshold
  comparison_operator                   = "GreaterThanOrEqualToThreshold"
  treat_missing_data                    = "missing"
  evaluate_low_sample_count_percentiles = "ignore"
  alarm_actions                         = [aws_sns_topic.alerts.arn]
}
resource "aws_cloudwatch_metric_alarm" "target_health" {
  alarm_name          = "${var.name_prefix}-ui-target-health"
  namespace           = "AWS/ApplicationELB"
  metric_name         = "HealthyHostCount"
  dimensions          = { LoadBalancer = var.alb_dimension, TargetGroup = var.target_group_dimension }
  statistic           = "Minimum"
  period              = 60
  evaluation_periods  = 3
  threshold           = 1
  comparison_operator = "LessThanThreshold"
  treat_missing_data  = "missing"
  alarm_actions       = [aws_sns_topic.alerts.arn]
}
locals {
  metric_panels = [
    { title = "Application failures / 5 min", metrics = [["StudioAnalytics", "RequestErrors", "Environment", "dev", "Service", "frontend"], ["StudioAnalytics", "RequestErrors", "Environment", "dev", "Service", "backend"]], stat = "Sum" },
    { title = "Frontend forwarding / backend p95 (ms)", metrics = [["StudioAnalytics", "RequestLatencyMs", "Environment", "dev", "Service", "frontend"], ["StudioAnalytics", "RequestLatencyMs", "Environment", "dev", "Service", "backend"]], stat = "p95" },
    { title = "UI target health", metrics = [["AWS/ApplicationELB", "HealthyHostCount", "LoadBalancer", var.alb_dimension, "TargetGroup", var.target_group_dimension]], stat = "Minimum" },
    { title = "ALB 5xx", metrics = [["AWS/ApplicationELB", "HTTPCode_ELB_5XX_Count", "LoadBalancer", var.alb_dimension], ["AWS/ApplicationELB", "HTTPCode_Target_5XX_Count", "LoadBalancer", var.alb_dimension]], stat = "Sum" },
    { title = "Aurora connections", metrics = [["AWS/RDS", "DatabaseConnections", "DBInstanceIdentifier", var.db_instance_identifier]], stat = "Average" },
    { title = "NAT connection errors", metrics = [["AWS/NATGateway", "ErrorPortAllocation", "NatGatewayId", var.nat_gateway_id]], stat = "Sum" },
    { title = "EKS cluster failed nodes (requires Container Insights)", metrics = [["ContainerInsights", "cluster_failed_node_count", "ClusterName", var.cluster_name]], stat = "Maximum" },
    { title = "Integration failures (only bounded operator probes)", metrics = [for d in ["aurora", "s3", "bedrock", "databricks-sql", "databricks-ai"] : ["StudioAnalytics", "IntegrationErrors", "Environment", "dev", "Service", "backend", "Dependency", d]], stat = "Sum" },
    { title = "Integration latency (ms)", metrics = [for d in ["aurora", "s3", "bedrock", "databricks-sql", "databricks-ai"] : ["StudioAnalytics", "IntegrationLatencyMs", "Environment", "dev", "Service", "backend", "Dependency", d]], stat = "Average" },
    { title = "S3 objects (daily metric)", metrics = [["AWS/S3", "NumberOfObjects", "BucketName", var.s3_bucket, "StorageType", "AllStorageTypes"]], stat = "Average" }
  ]
}
resource "aws_cloudwatch_dashboard" "studio" {
  dashboard_name = "${var.name_prefix}-operational-readiness"
  dashboard_body = jsonencode({
    widgets = [for n, p in local.metric_panels : {
      type       = "metric", x = (n % 2) * 12, y = floor(n / 2) * 6, width = 12, height = 6,
      properties = { title = p.title, region = "us-east-1", metrics = p.metrics, stat = p.stat, period = n == 9 ? 86400 : 300, view = "timeSeries" }
    }]
  })
}
output "application_log_group" { value = aws_cloudwatch_log_group.application.name }
output "alarm_topic_arn" { value = aws_sns_topic.alerts.arn }
output "dashboard_name" { value = aws_cloudwatch_dashboard.studio.dashboard_name }
