resource "aws_cloudwatch_event_rule" "cron" {
  count               = local.enable_schedule
  name                = "trigger-lambda-${var.function_name}"
  description         = "Trigger the lambda ${var.function_name}"
  schedule_expression = "cron(${var.schedule})"
}

resource "aws_cloudwatch_event_target" "uptime_lambda" {
  count     = local.enable_schedule
  rule      = aws_cloudwatch_event_rule.cron[0].name
  target_id = "TriggerLambdaUptimeFunction"
  arn       = aws_lambda_function.uptime.arn
}
