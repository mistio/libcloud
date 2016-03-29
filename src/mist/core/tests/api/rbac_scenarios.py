import sys
import json
import pprint
import random
import string
import pytest

from mist.io.tests.api.utils import *
from mist.core.tests.api.script_test import add_bash_script
# from mist.core.tests.api.key_test import TestSimpleUserKeyCycle

#############################################################################
# Helpers
#############################################################################


def get_teams_with_name(name, teams):
    return filter(lambda x: x['name'] == name, teams)


def get_random_team_name(existing_teams):
    while True:
        random_team_name = ''.join([random.choice(string.ascii_letters +
                                                    string.digits) for _ in
                                      range(6)])
        teams = get_teams_with_name(random_team_name, existing_teams)
        if len(teams) == 0:
            return random_team_name

##############################################################################
#Scenarios
##############################################################################
def test_0001_show_user_org_with_token(cache, pretty_print, mist_core,
                                      owner_api_token):
    print "\n>>> GETing / to get an owner org with token"
    response = mist_core.show_user_org(api_token=owner_api_token).get()
    assert_response_ok(response)
    rjson = json.loads(response.content)
    assert_is_not_none(rjson.get('id'),
                       "Did not get an id back in the response")
    cache.set('org/org_id', rjson['id'])
    print "Show owner's org: \n"
    pprint.pprint(response.json(), indent=3, stream=sys.stdout)
    print "Success!!!!"


def test_002_list_team(cache, pretty_print, mist_core,
                      owner_api_token):
    print "\n>>> GETing /teams to list an org's teams"
    org_id = cache.get('org/org_id','')
    response = mist_core.list_teams(org_id=org_id,
                                    api_token=owner_api_token).get()
    assert_response_ok(response)
    print "Show owner's teams: \n"
    pprint.pprint(response.json(), indent=3, stream=sys.stdout)
    print "Success!!!!"


def test_004_add_team(cache, pretty_print, mist_core,
                      owner_api_token):
    print "\n>>> POSTing /teams to add a team to org"
    org_id = cache.get('org/org_id','')

    response = mist_core.list_teams(org_id=org_id,
                                    api_token=owner_api_token).get()
    assert_response_ok(response)
    teams_list = json.loads(response.content)

    cache.set('team_tests/team_name',
                  get_random_team_name(teams_list))
    response = mist_core.add_team(name=cache.get('team_tests/team_name',''),
                                  description='description',
                                  org_id=org_id,
                                  api_token=owner_api_token).post()
    assert_response_ok(response)
    print "Show owner's team: \n"
    pprint.pprint(response.json(), indent=3, stream=sys.stdout)
    rjson = json.loads(response.content)
    assert_is_not_none(rjson.get('id'),
                       "Did not get an id back in the response")
    cache.set('team/team_id', rjson['id'])
    print "Success!!!"


def test_003_show_team(cache, pretty_print, mist_core,
                      owner_api_token):
    print "\n>>> GETing /team to show an org's team"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')
    response = mist_core.show_team(org_id=org_id, team_id=team_id,
                                    api_token=owner_api_token).get()
    assert_response_ok(response)
    print "Show owner's team: \n"
    pprint.pprint(response.json(), indent=3, stream=sys.stdout)
    print "Success!!!!"


def test_006_edit_team(cache, pretty_print, mist_core,
                      owner_api_token):
    print "\n>>> PUTing /team to edit an org's team"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')

    response = mist_core.list_teams(org_id=org_id,
                                    api_token=owner_api_token).get()
    assert_response_ok(response)
    teams_list = json.loads(response.content)

    cache.set('team_tests/team_name',
                  get_random_team_name(teams_list))
    response = mist_core.edit_team(org_id=org_id, team_id=team_id,
                                   name=cache.get('team_tests/team_name',''),
                                   description='description2',
                                   api_token=owner_api_token).put()
    assert_response_ok(response)
    print "Show owner's team: \n"
    pprint.pprint(response.json(), indent=3, stream=sys.stdout)
    print "Success!!!!"


def test_007_invite_member_to_team(cache, pretty_print, mist_core,
                      owner_api_token):
    print "\n>>> POSTing /team_members to invite a new member to an org's team"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')
    email = ''.join([random.choice(string.ascii_letters) for _ in range(6)])\
            +'@gmail.com'
    response = mist_core.invite_member_to_team(org_id=org_id, team_id=team_id,
                                               email=email,
                                     api_token=owner_api_token).post()
    assert_response_ok(response)
    member_id = json.loads(response.content)
    assert_is_not_none(member_id,
                       "Did not get an id back in the response")
    cache.set('member/member_id', member_id)
    a = cache.get('member/member_id','')
    print a
    print "Success!!!!"


def test_008_delete_member_from_team(cache, pretty_print, mist_core,
                      owner_api_token):
    print "\n>>> Deleteing /team_members to delete a member from an org's team"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')
    user_id = cache.get('member/member_id','')

    response = mist_core.delete_member_from_team(org_id=org_id, team_id=team_id,
                                               user_id=user_id,
                                     api_token=owner_api_token).delete()
    assert_response_ok(response)
    print "Success!!!!"


def test_009_edit_team_policy_operator(cache, pretty_print,
                              mist_core, owner_api_token):
    print "\n>>> Posting /team_policy to edit team policy"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')

    policy_operator = random.choice(["ALLOW","DENY"])
    response = mist_core.edit_team_policy_operator(org_id=org_id,
                                    team_id=team_id,
                                    policy_operator=policy_operator,
                                    api_token=owner_api_token).post()
    assert_response_ok(response)
    print "Success!!!!"


def test_010_append_rule_to_policy(cache, pretty_print,
                              mist_core, owner_api_token):
    print "\n>>> Posting /policy_rules to append new rule to policy"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')
    response = mist_core.list_keys(api_token=owner_api_token).get()
    assert_response_ok(response)
    keys_list = json.loads(response.content)
    for k in keys_list:
        cache.set('key/key_id', k['_real_id'])
        key_rid = cache.get('key/key_id', '')

        break

    response = mist_core.append_rule_to_policy(org_id=org_id, team_id=team_id,
                                          api_token=owner_api_token,
                                          operator="ALLOW", action="read",
                                          rtype="key", rid=key_rid,
                                          rtags={}).post()
    assert_response_ok(response)
    print "Success!!!!"


def test_011_insert_rule_to_policy(cache, pretty_print,
                              mist_core, owner_api_token):
    print "\n>>> Posting /policy_rules to append new rule to policy"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')
    response = mist_core.insert_rule_to_policy(org_id=org_id, team_id=team_id,
                                          api_token=owner_api_token,
                                          operator="ALLOW", action="read",
                                          rtype="key",
                                          rid=cache.get('key/key_id', ''),
                                          rtags={}, index_id=1).post()
    assert_response_ok(response)
    print "Success!!!!"


def test_012_edit_rule_to_policy(cache, pretty_print,
                              mist_core, owner_api_token):
    print "\n>>> Posting /policy_rules to append new rule to policy"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')
    response = mist_core.edit_rule_to_policy(org_id=org_id, team_id=team_id,
                                          api_token=owner_api_token,
                                          operator="ALLOW", action="read",
                                          rtype="key",
                                          rid=cache.get('key/key_id', ''),
                                          rtags={}, index_id=0).put()
    assert_response_ok(response)
    print "Success!!!!"


def test_013_list_policy(cache, pretty_print, mist_core, owner_api_token):
    print "\n>>> Getting /team_policy to list teams policy"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')
    response = mist_core.list_team_policy(org_id=org_id, team_id=team_id,
                                          api_token=owner_api_token).get()
    assert_response_ok(response)
    print "Success!!!!"


def test_014_delete_rule_from_policy(cache, pretty_print, mist_core,
                                     owner_api_token):
    print "\n>>> Deleting /policy_rules to append new rule to policy"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')
    response = mist_core.delete_rule_from_policy(org_id=org_id, team_id=team_id,
                                                 api_token=owner_api_token,
                                                 index_id=1).delete()
    assert_response_ok(response)
    print "Success!!!!"


def test_015_edit_team_policy(cache, pretty_print, mist_core, owner_api_token):
    print "\n>>> Puting /team_policy to save whole policy"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')

    response = mist_core.list_scripts(api_token=owner_api_token).get()
    assert_response_ok(response)
    script_list = json.loads(response.content)

    for s in script_list:
        cache.set('script/script_id', s['script_id'])
        script_rid = cache.get('script/script_id', '')
        break

    policy={"operator":"ALLOW","rules":[
    {"operator":"ALLOW","action":"add","rtype":"script",
     "rid":script_rid,"rtags":{}},
    {"operator":"ALLOW","action":"read","rtype":"script",
     "rid":script_rid,"rtags":{}}
    ]}

    response = mist_core.edit_team_policy(org_id=org_id, team_id=team_id,
                                                 api_token=owner_api_token,
                                          policy=policy).put()
    assert_response_ok(response)
    print "Success!!!!"

def test_016_delete_team(cache, pretty_print, mist_core,
                      owner_api_token):
    print "\n>>> DELETEing /team to delete an org's team"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')
    response = mist_core.delete_team(org_id=org_id, team_id=team_id,
                                     api_token=owner_api_token).delete()
    assert_response_ok(response)
    print "Success!!!!"


###############################################################################
#######################check the policy rules##################################
# first an owner add some policy rules
# a member try these rules

def test_017_member_vs_owner_policy(cache, pretty_print, mist_core,
                                      owner_api_token,
                                      member_api_token):
    # we must add the member to team first manually
    # for ws use team prod and member1@dr.dr

    # select a specific team from owner's teams
    org_id = cache.get('org/org_id','')
    response = mist_core.list_teams(org_id=org_id,
                                    api_token=owner_api_token).get()
    assert_response_ok(response)
    teams_list = json.loads(response.content)

    for t in teams_list:
        if t['name'] == 'prod':
            cache.set('team/team_prod', t['id'])
            team_id = cache.get('team/team_prod', '')
            break

    # create script
    add_bash_script(pretty_print, cache, mist_core,
                              valid_api_token=owner_api_token)

    script_rid = cache.get('script_tests/bash_script_id', '')

    # # create key, by key_name
    # key = TestSimpleUserKeyCycle()
    # key.test_add_key(pretty_print, cache, mist_core,
    #                  valid_api_token=owner_api_token)
    # key_rid = cache.get('keys_tests/simple_key_id', '')

    # for now
    response = mist_core.list_keys(api_token=owner_api_token).get()
    assert_response_ok(response)
    keys_list = json.loads(response.content)
    for k in keys_list:
        cache.set('keys_tests/simple_key_id', k['_real_id'])
        break
    key_rid = cache.get('keys_tests/simple_key_id', '')

    # edit policy for script and key
    policy={"operator":"ALLOW","rules":[
    {"operator":"ALLOW","action":"read","rtype":"script",
     "rid":script_rid,"rtags":{}},
    {"operator":"ALLOW","action":"read","rtype":"key",
     "rid":key_rid,"rtags":{}}
    ]}

    response = mist_core.edit_team_policy(org_id=org_id, team_id=team_id,
                                          api_token=owner_api_token,
                                          policy=policy).put()
    assert_response_ok(response)

    # check if member read this key and script
    response = mist_core.list_scripts(api_token=member_api_token).get()
    assert_response_ok(response)
    script_list = json.loads(response.content)

    for s in script_list:
        cache.set('script/script_id2', s['script_id'])
        script_rid2 = cache.get('script/script_id2', '')
        break

    response = mist_core.list_keys(api_token=member_api_token).get()
    assert_response_ok(response)
    keys_list = json.loads(response.content)

    for k in keys_list:
        cache.set('key/key_id2', k['_real_id'])
        key_rid2 = cache.get('key/key_id2', '')
        break

    assert_equal(key_rid, key_rid2)
    print "Success!!!!"