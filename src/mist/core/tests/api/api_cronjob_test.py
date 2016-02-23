import sys
import json
import pprint
import requests


def test_001_get_list_cronjobs_without_token(pretty_print, mist_core):
    print "\n>>>  GETing /cronjobs to get a list of all cronjobs without token"
    response = mist_core.list_cronjobs_entries(api_token='').get()
    assert response.status_code == 401, response.content
    print "Success!!!!"


def test_002_get_list_cronjobs_with_token(pretty_print, mist_core,
                                          valid_api_token):
    print "\n>>>  GETing /cronjobs to get a list of all Cronjobs"
    response = mist_core.list_cronjobs_entries(api_token= valid_api_token).get()
    assert response.status_code == requests.codes.ok, response.content

    print "Got a list of cronjobs: \n"
    pprint.pprint(response.json(), indent=3, stream=sys.stdout)
    print "Success!!!!"


def test_003_check_add_cronjob_entry(pretty_print,
                                     mist_core, email, script_id, expires,
                                     machines_per_cloud,
                                     valid_api_token):
    print "\n>>>  POSTing /cronjobs to add a chronjob without name"
    entry = {"every": 5,"period": "minutes"}

    response = mist_core.add_cronjob_entry(user=email, name=None,
                                           script_id=script_id,
                                           machines_per_cloud=machines_per_cloud,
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
    entry = {"every": 5,"period": "minutes"}

    response = mist_core.add_cronjob_entry(user=email, name='check',
                                           script_id=script_id,
                                           machines_per_cloud=machines_per_cloud,
                                           enabled=True, expires=expires,
                                           cronjob_type='interval',
                                           cronjob_entry=json.dumps(entry),
                                           api_token=valid_api_token).post()
    print(response.status_code)
    assert response.status_code == requests.codes.bad_request, response.content
    print "Success!!!"


def test_005_check_add_cronjob_entry_interval(pretty_print, cache,
                                     mist_core, email, script_id, expires,
                                     machines_per_cloud,
                                     valid_api_token):
    print "\n>>>  POSTing /cronjobs to add a chronjob with correct params, " \
          "type interval"
    entry = {"every": 5,"period": "minutes"}

    response = mist_core.add_cronjob_entry(user=email,
                                           name='check_add_interval',
                                           script_id=script_id,
                                           machines_per_cloud=machines_per_cloud,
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


def test_006_check_add_cronjob_entry_crontab(pretty_print,cache,
                                     mist_core, email, script_id, expires,
                                     machines_per_cloud,
                                     valid_api_token):
    print "\n>>>  POSTing /cronjobs to add a chronjob with correct params, " \
          "type crontab"
    entry = {'minute':'*/10'}

    response = mist_core.add_cronjob_entry(user=email, name='check_add_cron',
                                           script_id=script_id,
                                           machines_per_cloud=machines_per_cloud,
                                           enabled=True, expires=expires,
                                           cronjob_type='interval',
                                           cronjob_entry=json.dumps(entry),
                                           api_token=valid_api_token).post()
    assert response.status_code == requests.codes.ok, response.contentt
    assert response.json().get('id', None) is not None, "Did not get an " \
                                                        "id back in" \
                                                        " the response"
    cache.set('api_cronjob_test/cronjob_id_cron',
              response.json().get('id', None))

    print('Response body')
    print(response.json())
    print "Success!!!"


def test_007_check_add_cronjob_entry_one_off(pretty_print,cache,
                                     mist_core, email, script_id, expires,
                                     machines_per_cloud,
                                     valid_api_token):
    print "\n>>>  POSTing /cronjobs to add a chronjob with correct params, " \
          "type one-off"
    response = mist_core.add_cronjob_entry(user=email, name='check_add_one_off',
                                           script_id=script_id,
                                           machines_per_cloud=machines_per_cloud,
                                           enabled=True, expires=expires,
                                           cronjob_type='interval',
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


def test_009_check_add_cronjob_entry_action(pretty_print,cache,
                                     mist_core, email, script_id, expires,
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


def test_010_check_edit_cronjob_entry(pretty_print,mist_core,machines_per_cloud,
                                      script_id, cache, email, expires,
                                      valid_api_token):
    print "\n>>>  PUTing /cronjobs to edit a chronjob, interval--> crontab"
    entry = {'minute':'*/10','hour':'*/11'}

    response = mist_core.edit_cronjob_entry(user=email, name='check_edit_to cron',
                                            script_id=script_id,
                                            machines_per_cloud=machines_per_cloud,
                                            enabled=True,
                                            expires=expires,
                                            cronjob_type='crontab',
                                            cronjob_entry=json.dumps(entry),
                                            cronjob_id=cache.
                                            get('api_cronjob_test/cronjob_id_interval', ''),
                                            api_token=valid_api_token).put()
    print(response)
    assert response.status_code == requests.codes.ok, response.content
    print('Response body')
    print(response.json())
    print "Success!!!"


def test_011_check_edit_cronjob_entry(pretty_print,mist_core, script_id,cache,
                                      email, expires, valid_api_token,
                                      machines_per_cloud):
    print "\n>>>  PUTing /cronjobs to edit a chronjob, crontab--> one_off"
    response = mist_core.edit_cronjob_entry(user=email,
                                            name='check_edit_one_off',
                                            script_id=script_id,
                                            machines_per_cloud=machines_per_cloud,
                                            enabled=True, cronjob_type='one_off',
                                            cronjob_entry=expires,
                                            cronjob_id=cache.
                                            get('api_cronjob_test/cronjob_id_crontab', ''),
                                            api_token=valid_api_token).put()
    print(response)
    assert response.status_code == requests.codes.ok, response.content
    print('Response body')
    print(response.json())
    print "Success!!!"


def test_012_check_edit_cronjob_entry(pretty_print,mist_core,
                                      machines_per_cloud, script_id,
                                      expires, cache, email, valid_api_token):
    print "\n>>>  PUTing /cronjobs to edit a chronjob, action--> script"
    response = mist_core.edit_cronjob_entry(user=email, name='check_edit_script',
                                            script_id=script_id,
                                            machines_per_cloud= machines_per_cloud,
                                            enabled=True, cronjob_type='one_off',
                                            cronjob_entry=expires,
                                            cronjob_id=cache.
                                            get('api_cronjob_test/cronjob_id_action', ''),
                                            api_token=valid_api_token).put()
    print(response)
    assert response.status_code == requests.codes.ok, response.content
    print('Response body')
    print(response.json())
    print "Success!!!"


def test_013_check_show_cronjob_entry(pretty_print,mist_core,
                                      cache,valid_api_token):
    print "\n>>>  GETing /cronjobs to show a cronjob with correct id"
    response = mist_core.show_cronjobs_entry(cronjob_id=
                    cache.get('api_cronjob_test/cronjob_id_interval', ''),
                    api_token=valid_api_token).get()
    assert response.status_code == requests.codes.ok, response.content
    print('Response body')
    print(response.json())
    print "Success!!!!"


def test_014_check_delete_cronjob_entry(pretty_print,mist_core,
                                      cache,valid_api_token):
    print "\n>>>  DELETEing /clouds to delete a cloud with correct _id"
    response = mist_core.delete_cronjob(cronjob_id=
                    cache.get('api_cronjob_test/cronjob_id_interval', ''),
                    api_token=valid_api_token).delete()
    assert response.status_code == requests.codes.ok, response.content

    response = mist_core.delete_cronjob(cronjob_id=
                    cache.get('api_cronjob_test/cronjob_id_crontab', ''),
                    api_token=valid_api_token).delete()

    assert response.status_code == requests.codes.ok, response.content
    response = mist_core.delete_cronjob(cronjob_id=
                    cache.get('api_cronjob_test/cronjob_id_one_off', ''),
                    api_token=valid_api_token).delete()

    assert response.status_code == requests.codes.ok, response.content

    response = mist_core.delete_cronjob(cronjob_id=
                    cache.get('api_cronjob_test/cronjob_id_action', ''),
                    api_token=valid_api_token).delete()

    assert response.status_code == requests.codes.ok, response.content
    print "Success!!!!"

