output "lambda_function_arn" {
  value = aws_lambda_function.this.arn
}

output "lambda_function_name" {
  value = aws_lambda_function.this.function_name
}

output "lambda_role_arn" {
  value = aws_iam_role.lambda.arn
}

output "log_group_name" {
  value = aws_cloudwatch_log_group.lambda.name
}

output "eventbridge_rule_arn" {
  value = aws_cloudwatch_event_rule.ecr_push.arn
}
