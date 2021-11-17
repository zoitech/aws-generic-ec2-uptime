# aws-generic-ec2-uptime

Terraform module for managing EC2 instance server online and offline times

## Description

Terraform module which uses lambda for managing EC2 uptimes.

This module creates the following resources:

* Lambda function
* IAM Role
* IAM Policy
* Cloudwatch Event
* Cloudwatch Alarm
* SNS Topic

## Usage

```hcl
module "ec2_uptime" {
  source = "git::https://git.zoi.de/generic/tf-modules/aws-generic-ec2-uptime.git"
  account_alias     = "ak-project-name"
  region            = "eu-central-1"
```

It is possible to amend most variables such as schedule, names etc if desired:

```hcl
module "ec2_uptime" {
  source = "git::https://git.zoi.de/generic/tf-modules/aws-generic-ec2-uptime.git"
  # cloudwatch
  enable_schedule = true
  schedule = "0 * * * ? *"
  # sns
  sns_topic_name_ec2_uptime = "ec2-uptime"
  # iam
  function_role_name = "lambda-ec2-uptime"
  # lambda
  function_name                = "svc-ec2-uptime"
  timeout                      = "180"
  env_uptime_variables         = = {
    UPTIME_24x7    = "4-n;4-n;4-n;4-n;4-n;4-n;4-n"
    UPTIME_0x7     = "n-20;n-20;n-20;n-20;n-20;n-20;n-20"
    UPTIME_24x5    = "4-n;4-n;4-n;4-n;4-20;n-20;n-20"
    UPTIME_24x6    = "4-n;4-n;4-n;4-n;4-n;4-20;n-20"
    UPTIME_14x5    = "4-20;4-20;4-20;4-20;4-20;n-20;n-20"
    UPTIME_14x6    = "4-20;4-20;4-20;4-20;4-n;4-20;n-20"
    UPTIME_DEFAULT = "n-n;n-n;n-n;n-n;n-n;n-n;n-n"
  }
  env_uptime_tag_name_variable = "uptime"
  env_mode_variable            = "ENFORCE"
}
```

### Cron Job Schedule

By default "schedule" is set to "0 * * * ? *", which will cause cloudwatch to trigger the lambda once every hour on the hour.

### Lambda Uptime Environment Variable Values

The following uptime tag values are defined and evaluated by default via the variable "env_uptime_variables" (within lambda environment variables):

* UPTIME_24x7    = "4-n;4-n;4-n;4-n;4-n;4-n;4-n"
* UPTIME_0x7     = "n-20;n-20;n-20;n-20;n-20;n-20;n-20"
* UPTIME_24x5    = "4-n;4-n;4-n;4-n;4-20;n-20;n-20"
* UPTIME_24x6    = "4-n;4-n;4-n;4-n;4-n;4-20;n-20"
* UPTIME_14x5    = "4-20;4-20;4-20;4-20;4-20;n-20;n-20"
* UPTIME_14x6    = "4-20;4-20;4-20;4-20;4-n;4-20;n-20"
* UPTIME_DEFAULT = "n-n;n-n;n-n;n-n;n-n;n-n;n-n"

There are 7 blocks (mo-so) sperated by a ";".  
The left hand side of the block describes the start time, and the right hand side the stop time.  
A value of "n" implies the server's start or stop time should not be checked or handled.  


Examples:
- `8-n`: start at 8am, never stops.
- `8-22`: start at 8am, stops at 10pm.
- `n-22`: never start, stops at 10pm.


If no valid uptime is configured in the ec2 "uptime" tag (does not match the lambda uptime environment variables), **the UPTIME_DEFAULT = "n-n;n-n;n-n;n-n;n-n;n-n;n-n"** will be used. This will **not** start or stop an ec2 instance.

```UPTIME_<Alias>```: The resolution of an alias in the "uptime"'s tag value such as 24x7, will result to: (UPTIME_24x7).

#### Enforce/Permissive Mode

By default the variable "env_mode_variable" is set to "PERMISSIVE". This can also be set to "ENFORCE". Permissive will prevent the lambda function from starting or stopping all ec2 instances.

### ec2 Uptime Tag

ec2 instances are managed via their "uptime" tag. By default the tag key's name is "uptime", but this can be changed if you desire.

Based on the default configuration mentioned above, the following values would be supported in an ec2' "uptime" tag:

```hcl
24x7
0x7
24x5
24x6
14x5
14x6
```

### Monitoring and Alerts

Three cloudwatch alarms are created which monitor if the uptime lambda is executing regularly, is executing without errors and checking no python errors are generated. If a cloudwatch alarm goes into alarm status, an alert is sent to an SNS topic. Depending on who or which group email is subscribed to the SNS topic, they will receive any alarm notifications via email.

Currently it is no possible to automatically subscribe emails to an SNS topic via terraform, so subscriptions must be made manually. Please refer to [The issue topic here](https://github.com/pulumi/pulumi/issues/1660)

### To reference a tagged version

Please refer to [CHANGELOG.md](CHANGELOG.md) for the latest release.

```hcl
module "ec2_uptime" {
  source            = "git::https://git.zoi.de/generic/tf-modules/aws-generic-ec2-uptime.git?ref=3.1.0"
  account_alias     = "ak-project-name"
  region            = "eu-central-1"
}
```

## Authors

Module managed by Graham and Emerson.
