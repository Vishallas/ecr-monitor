variable "aws_region" {
  type    = string
  default = "us-east-1"
}

variable "lambda_name" {
  type    = string
  default = "ecr-image-monitor"
}

variable "image_size_limit_mb" {
  type    = number
  default = 500
}

variable "helpdesk_domain" {
  type        = string
  description = "Base URL of your helpdesk (e.g. https://helpdesk.example.com)"
}

variable "helpdesk_api_key" {
  type      = string
  sensitive = true
}

variable "ticket_email" {
  type        = string
  description = "Customer email used when creating tickets"
}

variable "ticket_subject" {
  type    = string
  default = "ECR Docker Image Size Alert"
}

variable "ticket_department" {
  type    = string
  default = "DevOps"
}

variable "ticket_type" {
  type    = string
  default = "Incident"
}

variable "ticket_support_type" {
  type    = string
  default = "Operation Requests"
}

variable "ticket_impact" {
  type    = string
  default = "High"
}

variable "ticket_urgency" {
  type    = string
  default = "High"
}

variable "ticket_priority" {
  type    = string
  default = "2"
}

variable "ticket_status" {
  type    = string
  default = "1"
}

variable "lambda_timeout" {
  type    = number
  default = 60
}

variable "lambda_memory_mb" {
  type    = number
  default = 128
}

variable "log_retention_days" {
  type    = number
  default = 14
}

variable "tags" {
  type    = map(string)
  default = {}
}
