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
            logger.info("Check region {}".format(region_name))
            # get all the instances for the given region
       
            for instance in aws_helper.load_ec2_instances(region_name):
                # retrieve the instance id
                instance_id = instance["InstanceId"]
                logger.info("{}: Start check".format(instance_id))
                try:
                    
                    # look for uptime tag in the instance.
                    uptime = get_uptime_details(instance, region_name)
                    # based on the instance's uptime_tag value and the lambda exection time, check if it's required to start the instance
                    start = instance_start_required(uptime)
                    # based on the instance's uptime_tag value and 
                    # the lambda exection time, check if it's required to stop the instance
                    stop = instance_stop_required(uptime)
                    
                    logger.info("{}: Start now: {}".format(instance_id, str(start)))
                    logger.info("{}: Stop now: {}".format(instance_id, str(stop)))
                    
                    # Start the instance
                    if start and not stop:
                        state = aws_helper.get_instance_state(instance, region_name)
                        if state == "stopped":
                            # --- NEW LOGGING ADDED HERE FOR TIMEOUT TROUBLESHOOTING ---
                            logger.info("{}: Initiating aws_helper.start_instance(). Waiting for AWS API response...".format(instance_id))
                            api_start_time = datetime.datetime.utcnow()
                            
                            aws_helper.start_instance(instance, region_name, mode)
                            
                            api_end_time = datetime.datetime.utcnow()
                            duration = (api_end_time - api_start_time).total_seconds()
                            logger.info("{}: aws_helper.start_instance() completed successfully in {} seconds.".format(instance_id, duration))
                            # ----------------------------------------------------------
                            
                            aws_helper.set_instance_msg(instance, region_name, "Instance started by uptime Tag")
        
                        else:
                            logger.warning("{}: Instance {} found in transitional state {} could not be started.".format(instance_id, instance_id, state))
                    
                    # Stop the instance
                    if stop and not start:
                        state = aws_helper.get_instance_state(instance, region_name)
                        if state == "running":
                            # --- NEW LOGGING ADDED HERE FOR TIMEOUT TROUBLESHOOTING ---
                            logger.info("{}: Initiating aws_helper.stop_instance(). Waiting for AWS API response...".format(instance_id))
                            api_start_time = datetime.datetime.utcnow()
                            
                            aws_helper.stop_instance(instance, region_name, mode)
                            
                            api_end_time = datetime.datetime.utcnow()
                            duration = (api_end_time - api_start_time).total_seconds()
                            logger.info("{}: aws_helper.stop_instance() completed successfully in {} seconds.".format(instance_id, duration))
                            # ----------------------------------------------------------
            
                            aws_helper.set_instance_msg(instance, region_name, "Shutdown reason: Planned stop by uptime Tag")
                        else:
                            logger.warning("{}: Instance {} found in transitional state {} could not be stopped.".format(instance_id, instance_id, state))
                    
                    if stop and start:
                        # Invalid behavior, write a log and don't touch the instance.
                        logger.warning("{}: Has an invalid behavior, start and stop at the same time should not be the case.".format(instance_id))
                
                except UnboundLocalError:
                    logger.warning("{}: Could not start or stop the instance {}.".format(instance_id, instance_id))
         
                except:
                    error_type, error_value = sys.exc_info()[:2]
                    logger.error("{}: Unexpected error {}: {}".format(instance_id, error_type, error_value))
    else:
        logger.error("Could not retrieve regions. Please check credentials.")
        
    logger.info("Time: "+str(datetime.datetime.now().time().hour))


def get_uptime_details(instance, region):
    uptime_tag = os.environ.get('UPTIME_TAG', 'Uptime')
    uptime_default = os.environ.get(
        'UPTIME_DEFAULT', 'n-n;n-n;n-n;n-n;n-n;n-n;n-n')
    uptime_result = uptime_default
    # Check if tags are set
    if "Tags" in instance:
        instance_id = instance["InstanceId"]
        logger.info("{}: Get uptime tag".format(instance_id))
        uptime_orginal = aws_helper.get_tag_value(instance["Tags"], uptime_tag)
     
        # check if uptime_tag set
        if uptime_orginal != None:
            logger.info("{}: Has explicit value: {}".format(instance_id, uptime_orginal))
            # Alias, are not allowed to hold ";"
            if ";" not in uptime_orginal:
                logger.info("{}: Looks like an alias, try to get: UPTIME_{}".format(instance_id, uptime_orginal))
                logger.info("{}: Has explicit value: {}".format(instance_id, uptime_orginal))
            
                # try to get from env
                if ('UPTIME_'+uptime_orginal) in os.environ:
                    uptime_result = os.environ['UPTIME_'+uptime_orginal]
                    logger.info("{}: Found Alias with value: {}".format(instance_id, uptime_result))
 
                else:
                    logger.info("{}: No Alias found for: {} (use default)".format(instance_id, uptime_orginal))
            else:
                logger.info("{}: Use explicit value: {}".format(instance_id, uptime_orginal))
                uptime_result = uptime_orginal
        else:
            logger.info("{}: No Tag {} found, use default: {}".format(instance_id, uptime_tag, uptime_default))
    else:
        logger.info("{}: No tags found at all, use default: {}".format(instance_id, uptime_default))
    
    # validate value
    re_pattern = re.compile(r'([0-9|n]{1,2}\-[0-9|n]{1,2};?){7}')
    if (re_pattern.match(uptime_result) == None):
        logger.info("{}: Uptime looks invalid, reset to default".format(instance_id))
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