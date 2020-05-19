import os
import re
import datetime
import aws_helper
import sys
import logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    # if env variable MODE is undefined set default to 'PERMISSIVE', which means "no-changes".
    # values for "MODE" can be PERMISSIVE or ENFORCE
    mode = os.environ.get('MODE', 'PERMISSIVE')
    regions = aws_helper.load_regions()
    # if regions have been retrieved:
    if(len(regions) > 0):
        # look into each region
        for region_name in regions:
            print("Check region {}".format(region_name))
            # get all the instances for the given region
            for instance in aws_helper.load_ec2_instances(region_name):
                # retrieve the instance id
                instance_id = instance["InstanceId"]
                aws_helper.res_log(instance_id, "Start check")
                try:
                    # look for uptime tag in the instance.
                    uptime = get_uptime_details(instance, region_name)
                    # based on the instance's uptime_tag value and the lambda exection time, check if it's required to start the instance
                    start = instance_start_required(uptime)
                    # based on the instance's uptime_tag value and the lambda exection time, check if it's required to stop the instance
                    stop = instance_stop_required(uptime)
                    aws_helper.res_log(
                        instance_id, "Start now: {type}".format(type=str(start)))
                    aws_helper.res_log(
                        instance_id, "Stop now: {type}".format(type=str(stop)))
                    # Start the instance
                    if start and not stop:
                        state = aws_helper.get_instance_state(instance, region_name)
                        if state == "stopped":
                            aws_helper.start_instance(instance, region_name, mode)
                            aws_helper.set_instance_msg(instance, region_name, "Instance started by uptime Tag")
                        else:
                            aws_helper.res_log(instance_id, "[WARNING] Instance {instance} found in transitional state {state} could not be started.".format(instance=instance_id, state=state))
                    # Stop the instance
                    if stop and not start:
                        state = aws_helper.get_instance_state(instance, region_name)
                        if state == "running":
                            aws_helper.stop_instance(instance, region_name, mode)
                            aws_helper.set_instance_msg(instance, region_name, "Shutdown reason: Planned stop by uptime Tag")
                        else:
                            aws_helper.res_log(instance_id, "[WARNING] Instance {instance} found in transitional state {state} could not be stopped.".format(
                                instance=instance_id, state=state))
                    if stop and start:
                        # Invalid behavior, write a log and don't touch the instance.
                        aws_helper.res_log(
                            instance_id, "[WARNING] Has an invalid behavior, start and stop at the same time should not be the case.")
                except UnboundLocalError:
                    aws_helper.res_log(instance_id, "[WARNING] Could not start or stop the instance {instance}.".format(instance=instance_id))
                except:
                    error_type, error_value = sys.exc_info()[:2]
                    aws_helper.res_log(instance_id, "[ERROR] Unexpected error {type}: {value}".format(
                        type=error_type, value=error_value))
    else:
        aws_helper.res_log(
            "", "[ERROR] Could not retrieve regions. Please check credentials.")
    print("Time: "+str(datetime.datetime.now().time().hour))


def get_uptime_details(instance, region):
    uptime_tag = os.environ.get('UPTIME_TAG', 'Uptime')
    uptime_default = os.environ.get(
        'UPTIME_DEFAULT', 'n-n;n-n;n-n;n-n;n-n;n-n;n-n')
    uptime_result = uptime_default
    # Check if tags are set
    if "Tags" in instance:
        instance_id = instance["InstanceId"]
        aws_helper.res_log(instance_id, "Get uptime tag")
        uptime_orginal = aws_helper.get_tag_value(instance["Tags"], uptime_tag)
        # check if uptime_tag set
        if uptime_orginal != None:
            aws_helper.res_log(
                instance_id, "Has explicit value: {orginal}".format(orginal=uptime_orginal))
            # Alias, are not allowed to hold ";"
            if ";" not in uptime_orginal:
                aws_helper.res_log(instance_id, "Looks like an alias, try to get: UPTIME_{orginal}".format(
                    orginal=uptime_orginal))
                aws_helper.res_log(
                    instance_id, "Has explicit value: {orginal}".format(orginal=uptime_orginal))
                # try to get from env
                if ('UPTIME_'+uptime_orginal) in os.environ:
                    uptime_result = os.environ['UPTIME_'+uptime_orginal]
                    aws_helper.res_log(
                        instance_id, "Found Alias with value: {value}".format(value=uptime_result))
                else:
                    aws_helper.res_log(instance_id, "[INFO] No Alias found for: {orginal} (use default)".format(
                        orginal=uptime_orginal))
            else:
                aws_helper.res_log(instance_id, "[INFO] Use explicit value: {orginal}".format(
                    orginal=uptime_orginal))
                uptime_result = uptime_orginal
        else:
            aws_helper.res_log(instance_id, "[INFO] No Tag {tag} found, use default: {default}".format(
                tag=uptime_tag, default=uptime_default))
    else:
        aws_helper.res_log(instance_id, "[INFO] No tags found at all, use default: {default}".format(
            default=uptime_default))
    # validate value
    re_pattern = re.compile(r'([0-9|n]{1,2}\-[0-9|n]{1,2};?){7}')
    if (re_pattern.match(uptime_result) == None):
        aws_helper.res_log(
            instance_id, "[INFO] Uptime looks invalid, reset to default")
        uptime_result = uptime_default
    return transform_uptime(uptime_result)


def transform_uptime(uptime):
    result = []
    splitted_uptime = uptime.split(";")
    for up in splitted_uptime:
        splitted_day_update = up.split("-")
        result.append(
            {"start": splitted_day_update[0], "stop": splitted_day_update[1]})
    return result


def instance_stop_required(uptime):
    now = datetime.datetime.utcnow()
    today_start_stop = uptime[now.weekday()]
    if today_start_stop["stop"] == str(now.time().hour):
        return True
    else:
        return False


def instance_start_required(uptime):
    now = datetime.datetime.utcnow()
    today_start_stop = uptime[now.weekday()]
    if today_start_stop["start"] == str(now.time().hour):
        return True
    else:
        return False
