import start_stop_ec2 as start_stop
import unittest
import datetime
import json
import os
import logging
logger = logging.getLogger()
logger.setLevel(logging.DEBUG)


class test_transform_uptime(unittest.TestCase):
    def test_hasRightLength(self):
        result = start_stop.transform_uptime(
            '8-22;8-22;8-22;8-22;8-22;n-0;n-0')
        self.assertEqual(len(result), 7)

    def test_hasRightValue(self):
        result = start_stop.transform_uptime(
            '8-22;8-22;8-22;8-22;8-22;n-0;n-0')
        self.assertEqual(result[6]['start'], 'n')


class test_instance_stop_required(unittest.TestCase):
    def setUp(self):
        now = datetime.datetime.utcnow()
        self.dummy_positive_uptime = start_stop.transform_uptime(
            '8-22;8-22;8-22;8-22;8-22;n-0;n-0')
        self.dummy_positive_uptime[now.weekday()]['start'] = str(
            now.time().hour)
        self.dummy_positive_uptime[now.weekday()]['stop'] = str(
            now.time().hour)
        self.dummy_positive_negative = start_stop.transform_uptime(
            'n-n;n-n;n-n;n-n;n-n;n-n;n-n')

    def test_postiveStop(self):
        result = start_stop.instance_stop_required(self.dummy_positive_uptime)
        self.assertTrue(result)

    def test_postiveStart(self):
        result = start_stop.instance_start_required(self.dummy_positive_uptime)
        self.assertTrue(result)

    def test_negativeStop(self):
        result = start_stop.instance_stop_required(
            self.dummy_positive_negative)
        self.assertFalse(result)

    def test_negativeStart(self):
        result = start_stop.instance_start_required(
            self.dummy_positive_negative)
        self.assertFalse(result)


class test_get_uptime_details(unittest.TestCase):
    region = "eu-central-1"

    def setUp(self):
        self.dummy_instance_full = json.loads('{"InstanceId":"i-123",\
                                                   "Tags":[\
                                                        {"Key":"Name","Value":"123"},\
                                                        {"Key":"Uptime","Value":"n-n;n-n;n-n;n-n;n-n;n-n;n-n"}\
                                                    ]}')
        self.dummy_instance_alias = json.loads('{"InstanceId":"i-123",\
                                                   "Tags":[\
                                                        {"Key":"Name","Value":"123"},\
                                                        {"Key":"Uptime","Value":"24x5"}\
                                                    ]}')
        self.dummy_instance_none = json.loads('{"InstanceId":"i-123",\
                                                   "Tags":[\
                                                        {"Key":"Name","Value":"123"}\
                                                    ]}')
        self.dummy_instance_invalide1 = json.loads('{"InstanceId":"i-123",\
                                                   "Tags":[\
                                                        {"Key":"Name","Value":"123"},\
                                                        {"Key":"Uptime","Value":"n-n;n-n;n-n;n-n;n-n;n-n;n-"}\
                                                    ]}')
        self.dummy_instance_invalide2 = json.loads('{"InstanceId":"i-123",\
                                                   "Tags":[\
                                                        {"Key":"Name","Value":"123"},\
                                                        {"Key":"Uptime","Value":"n-n;n-n;n-n;n-n;n-"}\
                                                    ]}')
        os.environ["UPTIME_24x5"] = "n-n;n-n;n-n;n-n;n-n;n-n;1-n"

    def test_full(self):
        result = start_stop.get_uptime_details(self.dummy_instance_full, self.region)
        self.assertEqual(result[6]['start'], 'n')

    def test_alias(self):
        result = start_stop.get_uptime_details(self.dummy_instance_alias, self.region)
        self.assertEqual(result[6]['start'], '1')

    def test_none(self):
        result = start_stop.get_uptime_details(self.dummy_instance_none, self.region)
        self.assertEqual(result[6]['stop'], 'n')

    def test_invalide1(self):
        result = start_stop.get_uptime_details(self.dummy_instance_invalide1, self.region)
        self.assertEqual(result[6]['stop'], 'n')

    def test_invalide2(self):
        result = start_stop.get_uptime_details(self.dummy_instance_invalide2, self.region)
        self.assertEqual(result[6]['stop'], 'n')


if __name__ == '__main__':
    unittest.main()
