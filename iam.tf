resource "aws_iam_role" "lambda" {
  count = local.create_ec2_uptime_resources

  name = var.function_role_name

  assume_role_policy = <<EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Action": "sts:AssumeRole",
      "Principal": {
        "Service": "lambda.amazonaws.com"
      },
      "Effect": "Allow",
      "Sid": ""
    }
  ]
}
EOF

}

resource "aws_iam_policy" "basic" {
  count = local.create_ec2_uptime_resources

  name = "${var.function_role_name}_permissions"

  description = "Basic Exec policy"
  policy      = local.role_permissions
}

resource "aws_iam_policy" "logging" {
  count = local.create_ec2_uptime_resources

  name = "${var.function_role_name}_logging"

  description = "Logging policy"
  policy      = <<EOF
{
    "Version": "2012-10-17",
    "Statement": [
      {
          "Action": [
              "logs:CreateLogGroup",
              "logs:CreateLogStream",
              "logs:PutLogEvents",
              "logs:TagResource",
              "logs:ListTagsForResource"
          ],
          "Resource": "arn:aws:logs:*:*:*",
          "Effect": "Allow"
      }
      ]
}
EOF
}

resource "aws_iam_policy" "kms_api_call" {
  count = local.support_ebs_encryption_key_arn

  name = "${var.function_role_name}_kms-api-calls"

  description = "Allow Lambda to perform KMS calls"
  policy      = <<EOF
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Sid": "VisualEditor0",
            "Effect": "Allow",
            "Action": [
                "kms:Decrypt",
                "kms:ReEncrypt*",
                "kms:Encrypt",
                "kms:GenerateDataKey*",
                "kms:DescribeKey",
                "kms:CreateGrant"
            ],
            "Resource": "${var.ebs_encryption_key_arn}"
        }
    ]
}
EOF
}

resource "aws_iam_role_policy_attachment" "basic_exec" {
  count = local.create_ec2_uptime_resources

  role       = aws_iam_role.lambda[count.index].name
  policy_arn = aws_iam_policy.basic[count.index].arn
}

resource "aws_iam_role_policy_attachment" "basic_logging" {
  count = local.create_ec2_uptime_resources

  role       = aws_iam_role.lambda[count.index].name
  policy_arn = aws_iam_policy.logging[count.index].arn
}

resource "aws_iam_role_policy_attachment" "kms_api_call" {
  count = local.support_ebs_encryption_key_arn

  role       = aws_iam_role.lambda[count.index].name
  policy_arn = aws_iam_policy.kms_api_call[0].arn
}

