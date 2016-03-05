import json
import random

from time import sleep

from mist.io.tests.api.utils import *


def test_machine_async_lifecycle_with_cronjob(pretty_print, mist_core,
                                              expires,
                                              cache,
                                              valid_api_token,
                                              random_ssh_key,
                                              random_bash_script):
    print "\n>>> GETing /clouds to find one that I will use"
    response = mist_core.list_clouds(api_token=valid_api_token).get()
    assert_response_ok(response)
    cloud_list = json.loads(response.content)
    assert_list_not_empty(cloud_list)
    test_cloud = None
    for cloud in cloud_list:
        if cloud['title'] == 'EC2':
            test_cloud = cloud
            break
    assert_is_not_none(test_cloud)
    cache.set('cronjob/cloud_id', test_cloud['id'])
    print "\n>>> POSTing /create machine with async=True and cronjob"
    machine_name = "testlikeapro" + \
                   str(random.randint(1, 10000)) + \
                   "_async_cron"
    cronjob_name = "cronjob" + str(random.randint(1, 10000))
    response = mist_core.create_machine(api_token=valid_api_token,
                                        cloud_id=cache.get('cronjob/cloud_id',
                                                           ''),
                                        name=machine_name,
                                        provider='ec2_ap_northeast',
                                        image='ami-27f90e27',
                                        size='t1.micro',
                                        key_id=random_ssh_key['id'],
                                        location='0',
                                        async=True,
                                        cron_enable=True,
                                        cron_type='one_off',
                                        cron_entry=expires,
                                        cron_script=random_bash_script[
                                            'script_id'],
                                        cron_name=cronjob_name).post()
    assert_response_ok(response)
    print "Machine creation command has been successful. Now polling!"
    cache.set('cronjob/job_id', json.loads(response.content)['job_id'])
    timer = 0
    while True:
        response = mist_core.show_job(job_id=cache.get('cronjob/job_id', ''),
                                      api_token=valid_api_token).get()
        assert_response_ok(response)
        print "Response while polling was: \n%s" % response.content
        job = json.loads(response.content)
        if filter(lambda item: item['action'] == 'post_deploy_finished',
                  job['logs']):
            print "success"
            break

        timer += 1
        if timer >= 100:
            print "timeout. not able to create machine"
            break

        sleep(5)
