## 3.7.0
ENHANCEMENTS:
* Switch Lambda logging to JSON format via `logging_config` block (CCM-64930)
* Replace `print` statements with `logger` calls in Python function code
BACKWARDS INCOMPATIBILITIES / NOTES:
* Minimum AWS provider version is now `>= 5.32.0` (required for `logging_config` support)

## 3.6.3
ENHANCEMENT:
* Adding variable `enable_ec2_uptime_module` to allow disabling the module. Defaults to `true` to maintain backward compatibility.

## 3.6.2
BUG FIX:
* Fixing missing commas in Locals.

## 3.6.1
ENHANCEMENTS:
* Changing parameter `is_enabled` to `state`.

## 3.6.0
ENHANCEMENTS:
* Added CloudWatch retention policy variable and set default retention period as 90 days.

DEPRECATION
* Parameter `is_enabled` will be removed in future versions of this module. For further information refer to the [official documentation](https://registry.terraform.io/providers/hashicorp/aws/5.27.0/docs/resources/cloudwatch_event_rule#is_enabled).

## 3.5.1
ENHANCEMENTS:
* Upgraded python to version 3.11

## 3.5.0
ENHANCEMENTS:
* Implement 20x5 tag

## 3.4.1
ENHANCEMENTS:
* Add TagsForResource permissions [#11](https://git.zoi.de/generic/tf-modules/aws-generic-ec2-uptime/-/issues/11)

## 3.4.0
ENHANCEMENTS:
* Add support for encrypted EBS volumes [#2](https://git.zoi.de/generic/tf-modules/aws-generic-ec2-uptime/-/issues/2)

## 3.3.0
ENHANCEMENTS:
* Upgraded python to version 3.9

## 3.2.0
ENHANCEMENTS:
* Upgraded terraform version to 1.0  [#8](https://git.zoi.de/generic/tf-modules/aws-generic-rds-uptime/-/issues/8)

BACKWARDS INCOMPATIBILITIES / NOTES:
* Terraform version 1.0.x

## 3.1.0

ENHANCEMENT:
* Upgrade to terraform 0.15 [#8](https://git.zoi.de/generic/tf-modules/aws-generic-ec2-uptime/-/issues/8)

BACKWARDS INCOMPATIBILITIES / NOTES:
* Terraform version 0.15.x

## 3.0.0

ENHANCEMENT:
* Upgrade to terraform 0.14 [#5](https://git.zoi.de/generic/tf-modules/aws-generic-ec2-uptime/-/issues/5)

BACKWARDS INCOMPATIBILITIES / NOTES:
* Terraform version 0.14.x

## 2.1.0

* Update runtime from python 3.6 to python 3.8 [#4](https://git.zoi.de/generic/tf-modules/aws-generic-ec2-uptime/-/issues/4)

## 2.0.0

ENHANCEMENT:
* Upgrade to terraform 0.13 [#3](https://git.zoi.de/generic/tf-modules/aws-generic-ec2-uptime/-/issues/3)

BACKWARDS INCOMPATIBILITIES / NOTES:
* Terraform version 0.13.x

## 1.0.3

BUG FIX
* Check the state of an instance before starting/stopping [#1](https://git.zoi.de/generic/tf-modules/aws-generic-ec2-uptime/-/issues/1).
* Fixed typos in log messages.

## 1.0.2

BUG FIX
* Check for terminated instances to prevent error message "UnboundLocalErrror" when starting/stopping.

## 1.0.1

IMPROVEMENTS
* Various fixes

## 1.0.0

* Initial Release

BACKWARDS INCOMPATIBILITIES / NOTES:
* Terraform version 0.12.x
