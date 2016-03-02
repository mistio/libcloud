import sys
import json
import random
import pprint
from time import sleep
import requests

from mist.io.tests.api.keys_test import private_key, public_key, \
    get_random_key_id, get_keys_with_id

from mist.core.tests.api.script_test import bash_script
from mist.core.tests.api.script_test import get_random_script_name
from mist.core.tests.api.script_test import get_scripts_with_name


#  TODO attention! this works for EC2 Tokyo
#  TODO for more extensive test we must delete machines, cronjobs and scripts
#  TODO change script_id, machine_per_clouds_hard_coded


def test_0001_create_machine_with_cronjob(pretty_print, mist_core, expires,
                                          cache, valid_api_token,
                                          random_ssh_key):
    print "\n>>>  setting/ environment variables for cronjob testing"

    print "\n>>> setting/ a random key from owner keys list"
    response = mist_core.list_keys(api_token=valid_api_token).get()
    assert response.status_code == requests.codes.ok, response.content
    keys_list = json.loads(response.content)
    cache.set('api_cronjob_test/key_id', get_random_key_id(keys_list))
    response = mist_core.add_key(id=cache.get('api_cronjob_test/key_id', ''),
                                 private=private_key,
                                 api_token=valid_api_token).put()
    assert response.status_code == requests.codes.ok, response.content

    response = mist_core.list_keys(api_token=valid_api_token).get()
    assert response.status_code == requests.codes.ok, response.content

    script = get_keys_with_id(cache.get('api_cronjob_test/key_id', ''),
                              json.loads(response.content))
    print script
    assert len(script) > 0, "Key was added through the api but is not " \
                            "visible in the list of keys"
    print "Success!!!"

    print "\n>>>  setting/ script_id from list_scripts"
    response = mist_core.list_scripts(api_token=valid_api_token).get()
    print response
    assert response.status_code == requests.codes.ok, response.content

    script_list = json.loads(response.content)
    cache.set('api_cronjob_test/bash_script_name',
              get_random_script_name(script_list))

    cache.get('api_cronjob_test/bash_script_name',
              get_random_script_name(script_list))

    response = mist_core.add_script(api_token=valid_api_token,
                                    name=cache.get(
                                        'api_cronjob_test/bash_script_name',
                                        ''),
                                    location_type='inline',
                                    exec_type='executable',
                                    script=bash_script).post()

    assert response.status_code == requests.codes.ok, response.content

    response = mist_core.list_scripts(api_token=valid_api_token).get()
    assert response.status_code == requests.codes.ok, response.content

    script = get_scripts_with_name(
        cache.get('api_cronjob_test/bash_script_name', ''),
        json.loads(response.content))
    assert len(script) > 0, \
        "Script was added but is not visible in the list of scripts"
    script = script[0]

    print "script id"
    print script['script_id']
    cache.set('api_cronjob_test/script_id', script['script_id'])
    print "Success!!!"

    print "\n>>>  setting/ cloud_id from list_clouds"
    response = mist_core.list_clouds(api_token=valid_api_token).get()
    print response
    assert response.status_code == requests.codes.ok, response.content

    cloud_list = json.loads(response.content)
    for cloud in cloud_list:
        if cloud['title'] == 'EC2 Tokyo':
            cache.set('api_cronjob_test/cloud_id', cloud['id'])
            break

    print "cloud_id"
    print cache.get('api_cronjob_test/cloud_id', '')

    print "\n>>> POSTing /create machine async=False with cronjob"
    machine_name = "TESTMCRON" + str(random.randint(1, 10000))
    cronjob_name = "cronjob" + str(random.randint(1, 10000))
    response = mist_core.create_machine(api_token=valid_api_token,
                                        cloud_id=cache.get(
                                            'api_cronjob_test/cloud_id',
                                            cloud['id']),
                                        name=machine_name,
                                        provider='ec2_ap_northeast',
                                        image='ami-27f90e27',
                                        size='t1.micro', key_id=cache.get(
            'api_cronjob_test/key_id', ''),
                                        location='0', cron_enable=True,
                                        cron_type='one_off',
                                        cron_entry=expires,
                                        cron_script=cache.get(
                                            'api_cronjob_test/script_id',
                                            script['script_id']),
                                        cron_name=cronjob_name,
                                        async=False).post()
    assert response.status_code == 200, response.content
    print "Success!!!!"

    print "\n>>> Polling job_id for 5 minutes"
    tempdict = json.loads(response.content)
    cache.set('api_job_test/job_id', tempdict['job_id'])

    print "\n>>> GETing /job with job_id"
    response = mist_core.show_job(job_id=
                                  cache.get('api_job_test/job_id', ''),
                                  api_token=valid_api_token).get()
    assert response.status_code == requests.codes.ok, response.content
    print "Success!!!!"
    job = json.loads(response.content)

    timer = 0
    while True:

        if filter(lambda item: item['action'] == 'post_deploy_finished',
                  job['logs']):
            print "success"
            break
        sleep(5)

        print "\n>>> GETing /job with job_id"
        response = mist_core.show_job(job_id=
                                      cache.get('api_job_test/job_id', ''),
                                      api_token=valid_api_token).get()
        job = json.loads(response.content)
        timer += 1
        if timer >= 100:
            print "timeout. not able to finished post deploy steps"
            break


def test_0002_create_machine_async_with_cronjob(pretty_print, mist_core,
                                                expires,
                                                cache, valid_api_token):
    print "\n>>> POSTing /create machine with async=True and cronjob"
    machine_name = "TESTMCRON" + str(random.randint(1, 10000))
    cronjob_name = "cronjob" + str(random.randint(1, 10000))
    response = mist_core.create_machine(api_token=valid_api_token,
                                        cloud_id=cache.get(
                                            'api_cronjob_test/cloud_id', ''),
                                        name=machine_name,
                                        provider='ec2_ap_northeast',
                                        image='ami-27f90e27',
                                        size='t1.micro', key_id=cache.get(
            'api_cronjob_test/key_id', ''),
                                        location='0', async=True,
                                        cron_enable=True,
                                        cron_type='one_off', cron_entry=expires,
                                        cron_script=cache.get(
                                            'api_cronjob_test/script_id', ''),
                                        cron_name=cronjob_name).post()
    assert response.status_code == 200, response.content
    print "Success!!!!"

    print "\n>>> Polling job_id for 5 minutes"
    tempdict = json.loads(response.content)
    cache.set('api_job_test/job_id', tempdict['job_id'])

    print "\n>>> GETing /job with job_id"
    response = mist_core.show_job(job_id=
                                  cache.get('api_job_test/job_id', ''),
                                  api_token=valid_api_token).get()
    assert response.status_code == requests.codes.ok, response.content
    print('Response body')
    print(response.json())

    print "Success!!!!"
    job = json.loads(response.content)
    timer = 0
    while True:

        if filter(lambda item: item['action'] == 'post_deploy_finished',
                  job['logs']):
            print "success"
            break
        sleep(5)

        print "\n>>> GETing /job with job_id"
        response = mist_core.show_job(job_id=
                                      cache.get('api_job_test/job_id', ''),
                                      api_token=valid_api_token).get()
        job = json.loads(response.content)
        timer += 1
        if timer >= 100:
            print "timeout. not able to create machine"
            break


def test_0003_create_machine(pretty_print, mist_core,
                             cache, valid_api_token):
    print "\n>>> POSTing /create machine"
    print "\n>>> always with random name"
    machine_name = "TESTCREATEMACHINE" + str(random.randint(1, 10000))

    response = mist_core.create_machine(api_token=valid_api_token,
                                        cloud_id=cache.get(
                                            'api_cronjob_test/cloud_id', ''),
                                        name=machine_name,
                                        provider='ec2_ap_northeast',
                                        image='ami-27f90e27',
                                        size='t1.micro', key_id=cache.get(
            'api_cronjob_test/key_id', ''),
                                        location='0', async=False).post()
    assert response.status_code == 200, response.content
    print "Success!!!!"

    print "\n>>> Polling job_id for 5 minutes"
    tempdict = json.loads(response.content)
    cache.set('api_job_test/job_id', tempdict['job_id'])

    print "\n>>> GETing /job with job_id"
    response = mist_core.show_job(job_id=
                                  cache.get('api_job_test/job_id', ''),
                                  api_token=valid_api_token).get()
    assert response.status_code == requests.codes.ok, response.content
    print('Response body')
    print(response.json())

    print "Success!!!!"
    job = json.loads(response.content)
    timer = 0
    while True:

        if filter(lambda item: item['action'] == 'machine_creation_finished',
                  job['logs']):
            print "success, machine creation finished"
            break
        # try this code if you want
        # sometimes finished_at = 0, and sometimes sometimes summary not appear
        # if bool(job.get('finished_at',None)):
        #     print "post_deployed_finished"
        #     print "Success!!!!"
        #     break
        #     #"finished_at" in job:
        #
        # if "summary" in job.keys() and job["summary"]["probe"]["success"]:
        #      print "machine creation and probed finished"
        #      print "Success!!!!"
        #      break
        # if "summary" in job.keys() and (job["summary"]["create"]["error"]
        #                                  or job["summary"]["probe"]["error"]):
        #     print"machine creation failure"
        #     break
        sleep(5)

        print "\n>>> GETing /job with job_id"
        response = mist_core.show_job(job_id=
                                      cache.get('api_job_test/job_id', ''),
                                      api_token=valid_api_token).get()
        job = json.loads(response.content)
        timer += 1
        if timer >= 100:
            print "timeout. not able to create machine"
            break


def test_0004_create_machine_async(pretty_print, mist_core,
                                   cache, valid_api_token):
    print "\n>>> POSTing /create machine with async=True"
    machine_name = "TESTCMASYNC" + str(random.randint(1, 10000))
    response = mist_core.create_machine(
        api_token=valid_api_token,
        cloud_id=cache.get('api_cronjob_test/cloud_id', ''),
        name=machine_name, provider='ec2_ap_northeast', image='ami-27f90e27',
        size='t1.micro', key_id=cache.get('api_cronjob_test/key_id', ''),
        location='0', async=True).post()
    assert response.status_code == 200, response.content
    print "Success!!!!"

    print "\n>>> Polling job_id for 5 minutes"
    tempdict = json.loads(response.content)
    cache.set('api_job_test/job_id', tempdict['job_id'])

    print "\n>>> GETing /job with job_id"
    response = mist_core.show_job(job_id=
                                  cache.get('api_job_test/job_id', ''),
                                  api_token=valid_api_token).get()
    assert response.status_code == requests.codes.ok, response.content
    print('Response body')
    print(response.json())

    print "Success!!!!"
    job = json.loads(response.content)
    timer = 0
    while True:

        if filter(lambda item: item['action'] == 'machine_creation_finished',
                  job['logs']):
            print "success, machine created"
            break
        sleep(5)

        print "\n>>> GETing /job with job_id"
        response = mist_core.show_job(job_id=
                                      cache.get('api_job_test/job_id', ''),
                                      api_token=valid_api_token).get()
        job = json.loads(response.content)
        timer += 1
        if timer >= 100:
            print "timeout. not able to create machine"
            break


def test_001_get_list_cronjobs_without_token(pretty_print, mist_core):
    print "\n>>>  GETing /cronjobs to get a list of all cronjobs without token"
    response = mist_core.list_cronjobs_entries(api_token='').get()
    assert response.status_code == 401, response.content
    print "Success!!!!"


def test_002_get_list_cronjobs_with_token(pretty_print, mist_core,
                                          valid_api_token):
    print "\n>>>  GETing /cronjobs to get a list of all Cronjobs"
    response = mist_core.list_cronjobs_entries(api_token=valid_api_token).get()
    assert response.status_code == requests.codes.ok, response.content

    print "Got a list of cronjobs: \n"
    pprint.pprint(response.json(), indent=3, stream=sys.stdout)
    print "Success!!!!"


def test_003_check_add_cronjob_entry(pretty_print,
                                     mist_core, email, script_id, expires,
                                     machines_per_cloud,
                                     valid_api_token):
    print "\n>>>  POSTing /cronjobs to add a chronjob without name"
    entry = {"every": 5, "period": "minutes"}

    response = mist_core.add_cronjob_entry(user=email, name=None,
                                           script_id=script_id,
                                           machines_per_cloud=
                                           machines_per_cloud,
                                           enabled=True, expires=expires,
                                           cronjob_type='interval',
                                           cronjob_entry=json.dumps(entry),
                                           api_token=valid_api_token).post()
    print(response.status_code)
    assert response.status_code == requests.codes.bad_request, response.content
    print "Success!!!"


def test_004_check_add_cronjob_entry(pretty_print,
                                     mist_core, email, script_id, expires,
                                     machines_per_cloud,
                                     valid_api_token):
    print "\n>>>  POSTing /cronjobs to add a chronjob without cronjob_type"
    entry = {"every": 5, "period": "minutes"}

    response = mist_core.add_cronjob_entry(user=email, name='check_failure',
                                           script_id=script_id,
                                           machines_per_cloud=
                                           machines_per_cloud,
                                           enabled=True, expires=expires,
                                           cronjob_type='',
                                           cronjob_entry=json.dumps(entry),
                                           api_token=valid_api_token).post()
    print(response.status_code)
    assert response.status_code == requests.codes.bad_request, response.content
    print "Success!!!"


def test_005_check_add_cronjob_entry_interval(pretty_print, cache,
                                              mist_core, email, script_id,
                                              expires,
                                              machines_per_cloud,
                                              valid_api_token):
    print "\n>>>  POSTing /cronjobs to add a chronjob with correct params, " \
          "type interval"
    entry = {"every": 5, "period": "minutes"}

    response = mist_core.add_cronjob_entry(user=email,
                                           name='check_add_interval',
                                           script_id=script_id,
                                           machines_per_cloud=
                                           machines_per_cloud,
                                           enabled=True, expires=expires,
                                           cronjob_type='interval',
                                           cronjob_entry=json.dumps(entry),
                                           api_token=valid_api_token).post()
    assert response.status_code == requests.codes.ok, response.content
    assert response.json().get('id', None) is not None, "Did not get an " \
                                                        "id back in" \
                                                        " the response"
    cache.set('api_cronjob_test/cronjob_id_interval',
              response.json().get('id', None))

    print('Response body')
    print(response.json())
    print "Success!!!"


def test_006_check_add_cronjob_entry_crontab(pretty_print, cache,
                                             mist_core, email, script_id,
                                             expires,
                                             machines_per_cloud,
                                             valid_api_token):
    print "\n>>>  POSTing /cronjobs to add a chronjob with correct params, " \
          "type crontab"
    entry = {'minute': '*/10'}

    response = mist_core.add_cronjob_entry(user=email, name='check_add_cron',
                                           script_id=script_id,
                                           machines_per_cloud=
                                           machines_per_cloud,
                                           enabled=True, expires=expires,
                                           cronjob_type='crontab',
                                           cronjob_entry=json.dumps(entry),
                                           api_token=valid_api_token).post()
    assert response.status_code == requests.codes.ok, response.content
    assert response.json().get('id', None) is not None, "Did not get an " \
                                                        "id back in" \
                                                        " the response"
    cache.set('api_cronjob_test/cronjob_id_crontab',
              response.json().get('id', None))

    print('Response body')
    print(response.json())
    print "Success!!!"


def test_007_check_add_cronjob_entry_one_off(pretty_print, cache,
                                             mist_core, email, script_id,
                                             expires,
                                             machines_per_cloud,
                                             valid_api_token):
    print "\n>>>  POSTing /cronjobs to add a chronjob with correct params, " \
          "type one-off"
    response = mist_core.add_cronjob_entry(user=email, name='check_add_one_off',
                                           script_id=script_id,
                                           machines_per_cloud=
                                           machines_per_cloud,
                                           enabled=True, expires=expires,
                                           cronjob_type='one_off',
                                           cronjob_entry=expires,
                                           api_token=valid_api_token).post()
    assert response.status_code == requests.codes.ok, response.content
    assert response.json().get('id', None) is not None, "Did not get an " \
                                                        "id back in" \
                                                        " the response"
    cache.set('api_cronjob_test/cronjob_id_one_off',
              response.json().get('id', None))

    print('Response body')
    print(response.json())
    print "Success!!!"


def test_009_check_add_cronjob_entry_action(pretty_print, cache,
                                            mist_core, email, script_id,
                                            expires,
                                            machines_per_cloud,
                                            valid_api_token):
    print "\n>>>  POSTing /cronjobs to add a chronjob with correct params, " \
          "for an action"
    response = mist_core.add_cronjob_entry(user=email, name='check_add_action',
                                           action='reboot',
                                           machines_per_cloud=machines_per_cloud,
                                           enabled=True, cronjob_type='one_off',
                                           cronjob_entry=expires,
                                           api_token=valid_api_token).post()
    assert response.status_code == requests.codes.ok, response.content
    assert response.json().get('id', None) is not None, "Did not get an " \
                                                        "id back in" \
                                                        " the response"
    cache.set('api_cronjob_test/cronjob_id_action',
              response.json().get('id', None))

    print('Response body')
    print(response.json())
    print "Success!!!"


def test_010_check_edit_cronjob_entry(pretty_print, mist_core,
                                      machines_per_cloud,
                                      script_id, cache, email, expires,
                                      valid_api_token):
    print "\n>>>  PUTing /cronjobs to edit a chronjob, interval--> crontab"
    entry = {'minute': '*/10', 'hour': '*/11'}

    response = mist_core.edit_cronjob_entry(user=email,
                                            name='check_edit_to cron',
                                            script_id=script_id,
                                            machines_per_cloud=
                                            machines_per_cloud,
                                            enabled=True,
                                            expires=expires,
                                            cronjob_type='crontab',
                                            cronjob_entry=json.dumps(entry),
                                            cronjob_id=cache.
                                            get('api_cronjob_test/cronjob'
                                                '_id_interval', ''),
                                            api_token=valid_api_token).put()
    print(response)
    assert response.status_code == requests.codes.ok, response.content
    print('Response body')
    print(response.json())
    print "Success!!!"


def test_011_check_edit_cronjob_entry(pretty_print, mist_core, script_id, cache,
                                      email, expires, valid_api_token,
                                      machines_per_cloud):
    print "\n>>>  PUTing /cronjobs to edit a chronjob, crontab--> one_off"
    response = mist_core.edit_cronjob_entry(user=email,
                                            name='check_edit_one_off',
                                            script_id=script_id,
                                            machines_per_cloud=
                                            machines_per_cloud,
                                            enabled=True, cronjob_type=
                                            'one_off',
                                            cronjob_entry=expires,
                                            cronjob_id=cache.
                                            get('api_cronjob_test/cronjob'
                                                '_id_crontab', ''),
                                            api_token=valid_api_token).put()
    print(response)
    assert response.status_code == requests.codes.ok, response.content
    print('Response body')
    print(response.json())
    print "Success!!!"


def test_012_check_edit_cronjob_entry(pretty_print, mist_core,
                                      machines_per_cloud, script_id,
                                      expires, cache, email, valid_api_token):
    print "\n>>>  PUTing /cronjobs to edit a chronjob, action--> script"
    response = mist_core.edit_cronjob_entry(user=email,
                                            name='check_edit_script',
                                            script_id=script_id,
                                            machines_per_cloud=
                                            machines_per_cloud,
                                            enabled=True,
                                            cronjob_type='one_off',
                                            cronjob_entry=expires,
                                            cronjob_id=cache.
                                            get('api_cronjob_test/cronjob'
                                                '_id_action', ''),
                                            api_token=valid_api_token).put()
    print(response)
    assert response.status_code == requests.codes.ok, response.content
    print('Response body')
    print(response.json())
    print "Success!!!"


def test_013_check_show_cronjob_entry(pretty_print, mist_core,
                                      cache, valid_api_token):
    print "\n>>>  GETing /cronjobs to show a cronjob with correct id"
    response = mist_core.show_cronjobs_entry(cronjob_id=
                                             cache.get(
                                                 'api_cronjob_test/cronjob_id_interval',
                                                 ''),
                                             api_token=valid_api_token).get()
    assert response.status_code == requests.codes.ok, response.content
    print('Response body')
    print(response.json())
    print "Success!!!!"


def test_014_check_delete_cronjob_entry(pretty_print, mist_core,
                                        cache, valid_api_token):
    print "\n>>>  DELETEing /clouds to delete a cloud with correct _id"
    response = mist_core.delete_cronjob(cronjob_id=
                                        cache.get(
                                            'api_cronjob_test/cronjob_id_interval',
                                            ''),
                                        api_token=valid_api_token).delete()
    assert response.status_code == requests.codes.ok, response.content

    response = mist_core.delete_cronjob(cronjob_id=
                                        cache.get(
                                            'api_cronjob_test/cronjob_id_crontab',
                                            ''),
                                        api_token=valid_api_token).delete()

    assert response.status_code == requests.codes.ok, response.content
    response = mist_core.delete_cronjob(cronjob_id=
                                        cache.get(
                                            'api_cronjob_test/cronjob_id_one_off',
                                            ''),
                                        api_token=valid_api_token).delete()

    assert response.status_code == requests.codes.ok, response.content

    response = mist_core.delete_cronjob(cronjob_id=
                                        cache.get(
                                            'api_cronjob_test/cronjob_id_action',
                                            ''),
                                        api_token=valid_api_token).delete()

    assert response.status_code == requests.codes.ok, response.content
    print "Success!!!!"
