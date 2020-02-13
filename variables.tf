# cloud watch
variable "enable_schedule" {
  type        = bool
  default     = false
  description = "Defines if the function should be sheduled to run."
}

variable "schedule" {
  type = string
  #default     = "0 22 * * ? *" (10pm, each day)
  default     = "0 * * * ? *" # (every hour)
  description = "When cloudwatch will trigger the function ."
}

# sns
variable "sns_topic_name_ec2_uptime" {
  description = "The name of the SNS topic for the EC2 uptime alarm notifications."
  type        = string
  default     = "lambda-ec2-uptime-error"
}

# iam
variable "function_role_name" {
  type        = string
  description = "The name of the function role."
  default     = "lambda-svc-ec2-uptime"
}

variable "role_permissions" {
  type        = string
  description = "The permissions of the function gets."
  default     = ""
}

# lambda
variable "function_name" {
  type        = string
  description = "The name of the function"
  default     = "ec2-uptime"
}

# variable "handler" {
#   type        = string
#   description = "The handler of the function."
#   default     = "start_stop.lambda_handler"
# }

# variable "runtime" {
#   type        = string
#   default     = "python3.6"
#   description = "The language of the function is written in."
# }

variable "timeout" {
  type        = string
  default     = "120"
  description = "How long the lambda should run before being stopped in seconds"
}

variable "env_variables" {
  description = "A map of the required environment variables"
  type        = map(string)
  default = {
    UPTIME_24x7    = "4-n;4-n;4-n;4-n;4-n;4-n;4-n"
    UPTIME_0x7     = "n-20;n-20;n-20;n-20;n-20;n-20;n-20"
    UPTIME_24x5    = "4-n;4-n;4-n;4-n;4-20;n-20;n-20"
    UPTIME_24x6    = "4-n;4-n;4-n;4-n;4-n;4-20;n-20"
    UPTIME_14x5    = "4-20;4-20;4-20;4-20;4-20;n-20;n-20"
    UPTIME_14x6    = "4-20;4-20;4-20;4-20;4-n;4-20;n-20"
    UPTIME_DEFAULT = "n-n;n-n;n-n;n-n;n-n;n-n;n-n"
    UPTIME_TAG     = "uptime"
    MODE           = "ENFORCE" #"PERMISSIVE"
  }
}





