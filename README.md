# aws-generic-ec2-uptime

Terraform module for managing EC2 instance server online and offline times

## Description

This module creates the following resources:

* Cloudwatch event rule + target (optional)
* IAM role and policies for the lambda
* Lambda function

## Default Variable Values

### Enable Cloudwatch Trigger

By default "enable_schedule" is set to "false"

### Cron Job Schedule

By default "schedule" is set to "0 * * * ? *", which will cause cloudwatch to trigger the lambda once every hour on the hour.

### Uptime Values

EC2 servers are managed via their "uptime" tag. The following uptime tag values to be checked are defined by default via the variable "env_variables":

* UPTIME_24x7    = "4-n;4-n;4-n;4-n;4-n;4-n;4-n"
* UPTIME_0x7     = "n-20;n-20;n-20;n-20;n-20;n-20;n-20"
* UPTIME_24x5    = "4-n;4-n;4-n;4-n;4-20;n-20;n-20"
* UPTIME_24x6    = "4-n;4-n;4-n;4-n;4-n;4-20;n-20"
* UPTIME_14x5    = "4-20;4-20;4-20;4-20;4-20;n-20;n-20"
* UPTIME_14x6    = "4-20;4-20;4-20;4-20;4-n;4-20;n-20"

There are 7 blocks (mo-so) sperated by a ";".  
The left side of the block describes the start time, and the righthand side the stop time.  
A value of "n" implies the server's start or stop time should not be checked or handled.  


Examples:
- `8-n`: start at 8am, never stop.
- `8-22`: start at 8am, stop at 10pm.
- `n-22`: never start, stop at 10pm.


```UPTIME_DEFAULT```: The default value if nothing is specified.
```UPTIME_<Alias>```: The resolution of an alias in the "uptime"'s tag value such as 24x7, will result to: (UPTIME_24x7).

## Usage

```hcl
module "svc_uptime" {
  source          = "git::https://github.com/zoitech/terraform-aws-lambda-uptime?ref=1.0.0"
  enable_schedule = true
  schedule        = "0 * * * ? *"
}
```