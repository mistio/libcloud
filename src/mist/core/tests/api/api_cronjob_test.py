import sys
import json
import pprint

from mist.io.tests.api.utils import *


def test_001_get_list_cronjobs_without_token(pretty_print, mist_core):
    print "\n>>> GETing /cronjobs to get a list of all cronjobs without token"
    response = mist_core.list_cronjobs_entries(api_token='').get()
    assert_response_unauthorized(response)
    print "Success!!!!"


def test_002_get_list_cronjobs_with_token(pretty_print, mist_core,
                                          valid_api_token):
    print "\n>>> GETing /cronjobs to get a list of all Cronjobs"
    response = mist_core.list_cronjobs_entries(api_token=valid_api_token).get()
    assert_response_ok(response)
    print "Got a list of cronjobs: \n"
    pprint.pprint(response.json(), indent=3, stream=sys.stdout)
    print "Success!!!!"


def test_003_check_add_cronjob_entry(pretty_print,
                                     mist_core, email, random_bash_script,
                                     expires,
                                     machines_per_cloud,
                                     valid_api_token):
    print "\n>>> POSTing /cronjobs to add a chronjob without name"
    entry = {"every": 5, "period": "minutes"}

    response = mist_core.add_cronjob_entry(user=email,
                                           name='',
                                           script_id=random_bash_script[
                                               'script_id'],
                                           machines_per_cloud=machines_per_cloud,
                                           enabled=True,
                                           expires=expires,
                                           cronjob_type='interval',
                                           cronjob_entry=json.dumps(entry),
                                           api_token=valid_api_token).post()
    assert_response_bad_request(response)
    print "Success!!!"


def test_004_check_add_cronjob_entry(pretty_print,
                                     mist_core, email, random_bash_script,
                                     expires,
                                     machines_per_cloud,
                                     valid_api_token):
    print "\n>>> POSTing /cronjobs to add a chronjob without cronjob_type"
    entry = {"every": 5, "period": "minutes"}

    response = mist_core.add_cronjob_entry(user=email,
                                           name='check_failure',
                                           script_id=random_bash_script[
                                               'script_id'],
                                           machines_per_cloud=machines_per_cloud,
                                           enabled=True,
                                           expires=expires,
                                           cronjob_type='',
                                           cronjob_entry=json.dumps(entry),
                                           api_token=valid_api_token).post()
    assert_response_bad_request(response)
    print "Success!!!"


def test_005_check_add_cronjob_entry(pretty_print,
                                      mist_core,
                                      email,
                                      random_bash_script,
                                      expired,
                                      machines_per_cloud,
                                      valid_api_token):
    print "\n>>> POSTing /cronjobs to add a chronjob with expired expiration date"

    response = mist_core.add_cronjob_entry(user=email,
                                           name='check_failure',
                                           script_id=random_bash_script[
                                               'script_id'],
                                           machines_per_cloud=machines_per_cloud,
                                           enabled=True,
                                           cronjob_type='one_off',
                                           cronjob_entry=expired,
                                           api_token=valid_api_token).post()
    assert_response_bad_request(response)
    print "Success!!!"


def test_006_check_add_cronjob_entry(pretty_print,
                                      mist_core,
                                      email,
                                      random_bash_script,
                                      expired,
                                      machines_per_cloud,
                                      valid_api_token):
    print "\n>>> POSTing /cronjobs to add a chronjob without wrong cronjob entry"

    response = mist_core.add_cronjob_entry(user=email,
                                           name='check_failure',
                                           script_id=random_bash_script[
                                               'script_id'],
                                           machines_per_cloud=machines_per_cloud,
                                           enabled=True,
                                           cronjob_type='one_off',
                                           cronjob_entry='bla',
                                           api_token=valid_api_token).post()
    assert_response_bad_request(response)
    print "Success!!!"


def test_007_check_add_cronjob_entry(pretty_print,
                                      mist_core,
                                      email,
                                      random_bash_script,
                                      expired,
                                      machines_per_cloud,
                                      valid_api_token):
    print "\n>>> POSTing /cronjobs to add a chronjob with wrong script_id"

    response = mist_core.add_cronjob_entry(user=email,
                                           name='check_failure',
                                           script_id=random_bash_script[
                                               'script_id'][:-1],
                                           machines_per_cloud=machines_per_cloud,
                                           enabled=True,
                                           cronjob_type='one_off',
                                           cronjob_entry='bla',
                                           api_token=valid_api_token).post()
    assert_response_bad_request(response)
    print "Success!!!"


def test_008_check_add_cronjob_entry_interval(pretty_print, cache,
                                              mist_core, email,
                                              random_bash_script,
                                              expires,
                                              machines_per_cloud,
                                              valid_api_token):
    print "\n>>> POSTing /cronjobs to add a chronjob with correct params, " \
          "type interval"
    entry = {"every": 5, "period": "minutes"}

    response = mist_core.add_cronjob_entry(user=email,
                                           name='check_add_interval',
                                           script_id=random_bash_script[
                                               'script_id'],
                                           machines_per_cloud=machines_per_cloud,
                                           enabled=True,
                                           expires=expires,
                                           cronjob_type='interval',
                                           cronjob_entry=json.dumps(entry),
                                           api_token=valid_api_token).post()
    assert_response_ok(response)
    rjson = json.loads(response.content)
    assert_is_not_none(rjson.get('id'),
                       "Did not get an id back in the response")
    cache.set('cronjob/cronjob_id_interval', rjson['id'])
    print "Success!!!"


def test_009_check_add_cronjob_entry_crontab(pretty_print, cache,
                                             mist_core, email,
                                             random_bash_script,
                                             expires,
                                             machines_per_cloud,
                                             valid_api_token):
    print "\n>>> POSTing /cronjobs to add a chronjob with correct params, " \
          "type crontab"
    entry = {'minute': '*/10'}

    response = mist_core.add_cronjob_entry(user=email,
                                           name='check_add_cron',
                                           script_id=random_bash_script[
                                               'script_id'],
                                           machines_per_cloud=
                                           machines_per_cloud,
                                           enabled=True,
                                           expires=expires,
                                           cronjob_type='crontab',
                                           cronjob_entry=json.dumps(entry),
                                           api_token=valid_api_token).post()
    assert_response_ok(response)
    rjson = json.loads(response.content)
    assert_is_not_none(rjson.get('id'),
                       "Did not get an id back in the response")
    cache.set('cronjob/cronjob_id_crontab', rjson['id'])
    print "Success!!!"


def test_010_check_add_cronjob_entry_one_off(pretty_print, cache,
                                             mist_core, email,
                                             random_bash_script,
                                             expires,
                                             machines_per_cloud,
                                             valid_api_token):
    print "\n>>> POSTing /cronjobs to add a chronjob with correct params, " \
          "type one-off"
    response = mist_core.add_cronjob_entry(user=email,
                                           name='check_add_one_off',
                                           script_id=random_bash_script[
                                               'script_id'],
                                           machines_per_cloud=
                                           machines_per_cloud,
                                           enabled=True,
                                           expires=expires,
                                           cronjob_type='one_off',
                                           cronjob_entry=expires,
                                           api_token=valid_api_token).post()
    assert_response_ok(response)
    rjson = json.loads(response.content)
    assert_is_not_none(rjson.get('id'),
                       "Did not get an id back in the response")
    cache.set('cronjob/cronjob_id_one_off', rjson['id'])
    print "Success!!!"


def test_011_check_add_cronjob_entry_action(pretty_print, cache,
                                            mist_core, email,
                                            random_bash_script,
                                            expires,
                                            machines_per_cloud,
                                            valid_api_token):
    print "\n>>> POSTing /cronjobs to add a chronjob with correct params, " \
          "for an action"
    response = mist_core.add_cronjob_entry(user=email, name='check_add_action',
                                           action='reboot',
                                           machines_per_cloud=machines_per_cloud,
                                           enabled=True,
                                           cronjob_type='one_off',
                                           cronjob_entry=expires,
                                           api_token=valid_api_token).post()
    assert_response_ok(response)
    rjson = json.loads(response.content)
    assert_is_not_none(rjson.get('id'),
                       "Did not get an id back in the response")
    cache.set('cronjob/cronjob_id_action', rjson['id'])
    print "Success!!!"


def test_012_check_edit_cronjob_entry(pretty_print, mist_core,
                                      machines_per_cloud,
                                      random_bash_script,
                                      cache,
                                      email,
                                      expired,
                                      valid_api_token):
    print "\n>>>  PUTing /cronjobs to edit a chronjob, with expired expiration"\
          " date"
    entry = {'minute': '*/10', 'hour': '*/11'}

    cronjob_id = cache.get('cronjob/cronjob_id_crontab', '')
    response = mist_core.edit_cronjob_entry(user=email,
                                            name='check_edit_to cron',
                                            script_id=random_bash_script[
                                                'script_id'],
                                            machines_per_cloud=
                                            machines_per_cloud,
                                            enabled=True,
                                            expires=expired,
                                            cronjob_type='crontab',
                                            cronjob_entry=json.dumps(entry),
                                            cronjob_id=cronjob_id,
                                            api_token=valid_api_token).put()
    assert_response_bad_request(response)
    print "Success!!!"


def test_013_check_edit_cronjob_entry(pretty_print, mist_core,
                                      machines_per_cloud,
                                      random_bash_script,
                                      cache,
                                      email,
                                      expired,
                                      valid_api_token):
    print "\n>>>  PUTing /cronjobs to edit a chronjob, with wrong script id"\
          " date"
    entry = {'minute': '*/10', 'hour': '*/11'}

    cronjob_id = cache.get('cronjob/cronjob_id_crontab', '')
    response = mist_core.edit_cronjob_entry(user=email,
                                            name='check_edit_to cron',
                                            script_id=random_bash_script[
                                                'script_id'][:-1],
                                            machines_per_cloud=
                                            machines_per_cloud,
                                            enabled=True,
                                            expires=expired,
                                            cronjob_type='crontab',
                                            cronjob_entry=json.dumps(entry),
                                            cronjob_id=cronjob_id,
                                            api_token=valid_api_token).put()
    assert_response_bad_request(response)
    print "Success!!!"


def test_014_check_edit_cronjob_entry(pretty_print, mist_core,
                                      machines_per_cloud,
                                      random_bash_script,
                                      cache,
                                      email,
                                      expired,
                                      valid_api_token):
    print "\n>>>  PUTing /cronjobs to edit a chronjob, with wrong scronjob" \
          " entry"
    entry = {'minute': '*/10/of bla', 'hour': '*/11'}

    cronjob_id = cache.get('cronjob/cronjob_id_crontab', '')
    response = mist_core.edit_cronjob_entry(user=email,
                                            name='check_edit_to cron',
                                            script_id=random_bash_script[
                                                'script_id'][:-1],
                                            machines_per_cloud=
                                            machines_per_cloud,
                                            enabled=True,
                                            expires=expired,
                                            cronjob_type='crontab',
                                            cronjob_entry=json.dumps(entry),
                                            cronjob_id=cronjob_id,
                                            api_token=valid_api_token).put()
    assert_response_bad_request(response)
    print "Success!!!"


def test_015_check_edit_cronjob_entry(pretty_print, mist_core,
                                      machines_per_cloud,
                                      random_bash_script,
                                      cache,
                                      email,
                                      expires,
                                      valid_api_token):
    print "\n>>>  PUTing /cronjobs to edit a chronjob, interval--> crontab"
    entry = {'minute': '*/10', 'hour': '*/11'}

    cronjob_id = cache.get('cronjob/cronjob_id_crontab', '')
    response = mist_core.edit_cronjob_entry(user=email,
                                            name='check_edit_to cron',
                                            script_id=random_bash_script[
                                                'script_id'],
                                            machines_per_cloud=
                                            machines_per_cloud,
                                            enabled=True,
                                            expires=expires,
                                            cronjob_type='crontab',
                                            cronjob_entry=json.dumps(entry),
                                            cronjob_id=cronjob_id,
                                            api_token=valid_api_token).put()
    assert_response_ok(response)
    print "Success!!!"


def test_016_check_edit_cronjob_entry(pretty_print, mist_core,
                                      machines_per_cloud,
                                      random_bash_script, cache, email, expires,
                                      valid_api_token):
    print "\n>>>  PUTing /cronjobs to edit a chronjob, interval--> crontab"
    entry = {'minute': '*/10', 'hour': '*/11'}

    cronjob_id = cache.get('cronjob/cronjob_id_crontab', '')
    response = mist_core.edit_cronjob_entry(user=email,
                                            name='check_edit_to cron',
                                            script_id=random_bash_script[
                                                'script_id'],
                                            machines_per_cloud=
                                            machines_per_cloud,
                                            enabled=True,
                                            expires=expires,
                                            cronjob_type='crontab',
                                            cronjob_entry=json.dumps(entry),
                                            cronjob_id=cronjob_id,
                                            api_token=valid_api_token).put()
    assert_response_ok(response)
    print "Success!!!"


def test_017_check_edit_cronjob_entry(pretty_print, mist_core,
                                      random_bash_script, cache,
                                      email, expires, valid_api_token,
                                      machines_per_cloud):
    print "\n>>>  PUTing /cronjobs to edit a chronjob, crontab--> one_off"
    cronjob_id = cache.get('cronjob/cronjob_id_crontab', '')
    response = mist_core.edit_cronjob_entry(user=email,
                                            name='check_edit_one_off',
                                            script_id=random_bash_script[
                                                'script_id'],
                                            machines_per_cloud=
                                            machines_per_cloud,
                                            enabled=True,
                                            cronjob_type='one_off',
                                            cronjob_entry=expires,
                                            cronjob_id=cronjob_id,
                                            api_token=valid_api_token).put()
    assert_response_ok(response)
    print "Success!!!"


def test_018_check_edit_cronjob_entry(pretty_print, mist_core,
                                      machines_per_cloud, random_bash_script,
                                      expires, cache, email, valid_api_token):
    print "\n>>>  PUTing /cronjobs to edit a chronjob, action--> script"
    cronjob_id = cache.get('cronjob/cronjob_id_action', '')
    response = mist_core.edit_cronjob_entry(user=email,
                                            name='check_edit_script',
                                            script_id=random_bash_script[
                                                'script_id'],
                                            machines_per_cloud=
                                            machines_per_cloud,
                                            enabled=True,
                                            cronjob_type='one_off',
                                            cronjob_entry=expires,
                                            cronjob_id=cronjob_id,
                                            api_token=valid_api_token).put()
    assert_response_ok(response)
    print "Success!!!"


def test_019_check_show_cronjob_entry(pretty_print, mist_core,
                                      cache, valid_api_token):
    print "\n>>>  GETing /cronjobs to show a cronjob with correct id"
    response = mist_core.show_cronjobs_entry(
        cronjob_id=cache.get('cronjob/cronjob_id_interval', ''),
        api_token=valid_api_token).get()
    assert_response_ok(response)
    print response.content
    print "Success!!!!"


def test_020_check_delete_cronjob_entry(pretty_print, mist_core,
                                        cache, valid_api_token):
    print "\n>>>  DELETEing /clouds to delete a cloud with correct _id"

    response = mist_core.delete_cronjob(
        cronjob_id=cache.get('cronjob/cronjob_id_interval', ''),
        api_token=valid_api_token).delete()
    assert_response_ok(response)

    response = mist_core.delete_cronjob(cronjob_id=
    cache.get(
        'cronjob/cronjob_id_crontab',
        ''),
        api_token=valid_api_token).delete()
    assert_response_ok(response)

    response = mist_core.delete_cronjob(cronjob_id=
    cache.get(
        'cronjob/cronjob_id_one_off',
        ''),
        api_token=valid_api_token).delete()
    assert_response_ok(response)

    response = mist_core.delete_cronjob(
        cronjob_id=cache.get('cronjob/cronjob_id_action', ''),
        api_token=valid_api_token).delete()
    assert_response_ok(response)

    print "Success!!!!"
