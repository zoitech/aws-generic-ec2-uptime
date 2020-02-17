from moto import mock_ec2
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


@mock_ec2
class test_load_sgs(unittest.TestCase):
    def setUp(self):
        mock_create_sg("test_1", "vpc-123456")

    def test_hasLen(self):
        result = aws_helper.load_sgs(region)
        self.assertEqual(len(result), 3)

    def test_hasLen(self):
        result = aws_helper.load_sgs(region)
        self.assertEqual(result[-1]["GroupName"], "test_1")


@mock_ec2
class test_del_sg(unittest.TestCase):
    def setUp(self):
        self.sg_id = mock_create_sg("test_2", "vpc-123456")

    def test_onLeft(self):
        before = aws_helper.load_sgs(region)
        aws_helper.del_sg(region, self.sg_id)
        after = aws_helper.load_sgs(region)
        self.assertEqual(len(before)-len(after), 1)


@mock_ec2
class test_load_ec2_instances(unittest.TestCase):
    def setUp(self):
        mock_run_instace("test_1", "24x7")
        mock_run_instace("test_2", "0x7")

    def test_hasLen(self):
        result = aws_helper.load_ec2_instances(region)
        self.assertEqual(len(result), 2)


@mock_ec2
class test_load_regions(unittest.TestCase):
    def test_hasLen(self):
        result = aws_helper.load_regions()
        self.assertEqual(len(result), 16)


@mock_ec2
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


if __name__ == '__main__':
    unittest.main()
