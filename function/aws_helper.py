import boto3
import os
import re
import logging
logger = logging.getLogger()

ec2 = boto3.client('ec2',region_name='eu-west-1')

def start_instance(instance,region,mode):
    """Starts an instance, if mode equals to 'ENFORCE'

    """
    instance_id = instance["InstanceId"]
    if not instance["State"]["Name"] == "running":
        if(mode == "ENFORCE"):
            res_log(instance_id,"Starting")
            ec2 = boto3.client('ec2',region)
            ec2.start_instances(InstanceIds=[instance_id])
        else:
            res_log(instance_id,"Starting - SKIPPED as not in ENFORCE mode")
    else:
        res_log(instance_id,"Starting - SKIPPED due to state {state}".format(state=instance["State"]["Name"]))

def stop_instance(instance,region,mode):
    """Stops an instance, if mode equals to 'ENFORCE'

    """
    instance_id = instance["InstanceId"]
    if (not instance["State"]["Name"] == "stopped") and (not instance["State"]["Name"] == "terminated"):
        if(mode == "ENFORCE"):
            res_log(instance_id,"Stopping")
            ec2 = boto3.client('ec2',region)
            ec2.stop_instances(InstanceIds=[instance_id])
        else:
            res_log(instance_id,"Stopping - SKIPPED as not in ENFORCE mode")
    else:
        res_log(instance_id,"Stopping - SKIPPED due to state {state}".format(state=instance["State"]["Name"]))

def set_instance_msg(instance,region,message):
    """Add a 'Meessage' tag with the value of message to the give instance.

    """
    set_ec2_tag(res_id=instance["InstanceId"],region=region,key="Message",value=message)

def set_ec2_tag(res_id, region, key, value):
    """Add a 'Meessage' tag with the value of message to the give ressource (instance, vol etc.).

    """
    res_log(res_id,"Set {key} to {value}".format(key=key,value=value))
    ec2 = boto3.client('ec2',region)
    ec2.create_tags(Resources=[res_id],Tags=[{"Key":key,"Value":value}])

def get_tag_value(tags,keyname):
    """Returns the value a Key keyname of a Key/Value map. If not found the value is None

    """
    for item in tags:
        if(item["Key"] == keyname):
            return item["Value"]
    return None

def get_configTag_value(tags,keyname):
    """Returns the value a Key keyname of a Key/Value map. If not found the value is None
    This function is for AWS config where key/value are written lowerCase other then on the rest of the APIs.

    """
    if keyname in tags:
        return tags[keyname]
    return None

def load_ec2_instances(region):
    """Returns a list of all instances in the given region.

    """
    ec2 = boto3.client('ec2',region)
    instances = []
    paginator = ec2.get_paginator("describe_instances")
    pages = paginator.paginate()
    for page in pages:
        for reservation in page["Reservations"]:
            for instance in reservation["Instances"]:
                instances.append(instance)
    return instances

def load_sgs(region):
    """Returns a list of all security groups in the given region.

    """
    ec2 = boto3.client('ec2',region)
    security_groups = []
    paginator = ec2.get_paginator('describe_security_groups')
    security_groups_pages = paginator.paginate()
    for page in security_groups_pages:
        security_groups = security_groups +page["SecurityGroups"]
    return security_groups

def load_regions():
    """Returns a list of all regions.

    """
    try:
        ec2 = boto3.client('ec2','eu-west-1')
        regions = ec2.describe_regions()
        return regions["Regions"]
    except :
        print("Error fetching regions, fallback to empty list.")
        return []

def load_ebs(region):
    """Returns a list of all volumes in the given region.

    """
    ec2 = boto3.client('ec2',region)
    vols = []
    paginator = ec2.get_paginator('describe_volumes')
    vols_pages = paginator.paginate()
    for page in vols_pages:
        vols = vols + page["Volumes"]
    return vols

def get_instance_tags(instances,id):
    """Returns the tags from a given list of instnaces where the instance id equals to id. If not found an empty array is returned.

    """
    for instance in instances:
        if(instance["InstanceId"] == id):
            return instance["Tags"]
    return []

def del_sg(region,id):
    """Tries to delete a securitygroup. As only ununsed sgs can be removed  True or False is returned in relations if the group could be removed.

    """
    ec2 = boto3.client('ec2',region)
    try:
        ec2.delete_security_group(GroupId=id)
        return True
    except:
        return False

def res_log(id,message,lvl=logging.INFO):
    """Log a message with id as prefix.

    """
    full_message="{id}\t{message}".format(id=id,message=message)
    logger.log(lvl, full_message)
