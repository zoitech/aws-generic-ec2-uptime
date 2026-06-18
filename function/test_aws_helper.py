from moto import mock_aws
import aws_helper
import unittest
import json
import boto3
import logging
logger = logging.getLogger()
logger.setLevel(logging.DEBUG)


# helper functions
region = "eu-central-1"


def mock_create_sg(name, vpc):
    ec2 = boto3.client('ec2', region)
    result = ec2.create_security_group(
        Description=name,
        GroupName=name,
        VpcId=vpc
    )
    return result["GroupId"]


def mock_run_instace(name, uptime):
    ec2 = boto3.client('ec2', region)
    sns = ec2.describe_subnets()["Subnets"]
    img = ec2.describe_images()["Images"]
    result = ec2.run_instances(
        ImageId=img[0]["ImageId"],
        MinCount=1,
        MaxCount=1,
        InstanceType='t2.small',
        KeyName="dummy",
        SubnetId=sns[0]["SubnetId"],
        TagSpecifications=[{
            'ResourceType': 'instance',
            'Tags': [
                {
                    'Key': 'Name',
                    'Value': name
                },
                {
                    'Key': 'Uptime',
                    'Value': uptime
                }
            ]}]
    )
    return result["Instances"][0]["InstanceId"]


class test_get_tag_value(unittest.TestCase):
    def setUp(self):
        self.dummy_tags = json.loads('[\
                                        {"Key":"Name","Value":"TestServer"},\
                                        {"Key":"Uptime","Value":"24x5"}\
                                      ]')

    def test_hasRightValue(self):
        result = aws_helper.get_tag_value(self.dummy_tags, "Uptime")
        self.assertEqual(result, "24x5")

    def test_hasNone(self):
        result = aws_helper.get_tag_value(self.dummy_tags, "Something")
        self.assertEqual(result, None)


class test_get_configTag_value(unittest.TestCase):
    def setUp(self):
        self.dummy_tags = json.loads('{"Name":"TestServer",\
                                       "Uptime":"24x5"\
                                      }')

    def test_hasRightValue(self):
        result = aws_helper.get_configTag_value(self.dummy_tags, "Uptime")
        self.assertEqual(result, "24x5")

    def test_hasNone(self):
        result = aws_helper.get_configTag_value(self.dummy_tags, "Something")
        self.assertEqual(result, None)


class test_get_instance_tags(unittest.TestCase):
    def setUp(self):
        self.dummy_instance = json.loads('[\
                                            {"InstanceId":"i-123","Tags":[\
                                                {"Key":"Name","Value":"123"},\
                                                {"Key":"Uptime","Value":"24x5"}\
                                                ]},\
                                            {"InstanceId":"i-345","Tags":[\
                                                {"Key":"Name","Value":"345"},\
                                                {"Key":"Uptime","Value":"24x5"}\
                                                ]}\
                                            ]')

    def test_hasRightValue(self):
        result = aws_helper.get_instance_tags(self.dummy_instance, "i-123")
        self.assertEqual(result[0]["Value"], "123")

    def test_hasAnEmptyArayElse(self):
        result = aws_helper.get_instance_tags(self.dummy_instance, "i-fff")
        self.assertEqual(result, [])


@mock_aws
class test_load_sgs(unittest.TestCase):
    def setUp(self):
        mock_create_sg("test_1", "vpc-123456")

    def test_hasLen(self):
        result = aws_helper.load_sgs(region)
        self.assertEqual(len(result), 3)

    def test_hasLen(self):
        result = aws_helper.load_sgs(region)
        self.assertEqual(result[-1]["GroupName"], "test_1")


@mock_aws
class test_del_sg(unittest.TestCase):
    def setUp(self):
        self.sg_id = mock_create_sg("test_2", "vpc-123456")

    def test_onLeft(self):
        before = aws_helper.load_sgs(region)
        aws_helper.del_sg(region, self.sg_id)
        after = aws_helper.load_sgs(region)
        self.assertEqual(len(before)-len(after), 1)


@mock_aws
class test_load_ec2_instances(unittest.TestCase):
    def setUp(self):
        mock_run_instace("test_1", "24x7")
        mock_run_instace("test_2", "0x7")

    def test_hasLen(self):
        result = aws_helper.load_ec2_instances(region)
        self.assertEqual(len(result), 2)


@mock_aws
class test_load_regions(unittest.TestCase):
    def test_hasLen(self):
        result = aws_helper.load_regions()
        self.assertEqual(len(result), 16)


@mock_aws
class test_set_instance_msg(unittest.TestCase):
    def setUp(self):
        self.instance_id = mock_run_instace("test_1", "24x7")

    def test_hasValue(self):
        target_instance = json.loads(
            '{{"InstanceId":"{}"}}'.format(self.instance_id))
        aws_helper.set_instance_msg(target_instance, region, "test")
        instances = aws_helper.load_ec2_instances(region)
        tags = aws_helper.get_instance_tags(instances, self.instance_id)
        result = aws_helper.get_tag_value(tags, "Message")
        self.assertEqual(result, "test")

# not tested yet
# stop_instance
# start_instance
# set_ec2_tag
# load_ebs


# --- Logging behavior tests ---
from unittest.mock import patch, MagicMock


class test_load_regions_logging(unittest.TestCase):
    @patch('aws_helper.boto3.session.Session', side_effect=Exception("connection error"))
    @patch('aws_helper.logger')
    def test_logs_error_on_exception(self, mock_logger, mock_session):
        """load_regions() should call logger.error (not print) when an exception occurs."""
        result = aws_helper.load_regions()
        self.assertEqual(result, [])
        mock_logger.error.assert_called_once()
        # Verify the message content
        call_args = mock_logger.error.call_args[0][0]
        self.assertIn("Fetching regions", call_args)

    @patch('aws_helper.boto3.session.Session', side_effect=Exception("connection error"))
    @patch('builtins.print')
    def test_does_not_use_print(self, mock_print, mock_session):
        """load_regions() should NOT use print for error output."""
        aws_helper.load_regions()
        mock_print.assert_not_called()


@mock_aws
class test_load_ec2_instances_logging(unittest.TestCase):
    @patch('aws_helper.boto3.client', side_effect=Exception("access denied"))
    @patch('aws_helper.logger')
    def test_logs_info_on_exception(self, mock_logger, mock_client):
        """load_ec2_instances() should call logger.info (not print) when an exception occurs."""
        result = aws_helper.load_ec2_instances("eu-central-1")
        self.assertEqual(result, [])
        mock_logger.info.assert_called_once()
        call_args = mock_logger.info.call_args[0]
        self.assertIn("eu-central-1", call_args)

    @patch('aws_helper.boto3.client', side_effect=Exception("access denied"))
    @patch('builtins.print')
    def test_does_not_use_print(self, mock_print, mock_client):
        """load_ec2_instances() should NOT use print for error output."""
        aws_helper.load_ec2_instances("eu-central-1")
        mock_print.assert_not_called()


class test_get_instance_state_logging(unittest.TestCase):
    @patch('aws_helper.boto3.client')
    @patch('aws_helper.logger')
    def test_logs_info_on_exception(self, mock_logger, mock_client):
        """get_instance_state() should call logger.info (not print) when an exception occurs."""
        mock_ec2 = MagicMock()
        mock_ec2.describe_instance_status.side_effect = Exception("not found")
        mock_client.return_value = mock_ec2

        instance = {"InstanceId": "i-12345"}
        result = aws_helper.get_instance_state(instance, "eu-central-1")
        self.assertEqual(result, "NULL")
        mock_logger.info.assert_called_once()
        call_args = mock_logger.info.call_args[0]
        self.assertIn("i-12345", call_args)

    @patch('aws_helper.boto3.client')
    @patch('builtins.print')
    def test_does_not_use_print(self, mock_print, mock_client):
        """get_instance_state() should NOT use print for error output."""
        mock_ec2 = MagicMock()
        mock_ec2.describe_instance_status.side_effect = Exception("not found")
        mock_client.return_value = mock_ec2

        instance = {"InstanceId": "i-12345"}
        aws_helper.get_instance_state(instance, "eu-central-1")
        mock_print.assert_not_called()


if __name__ == '__main__':
    unittest.main()
