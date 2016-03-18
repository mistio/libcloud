import sys
import json
import pprint

from mist.io.tests.api.utils import *


def test_001_show_user_org_without_token(pretty_print, mist_core):
    print "\n>>> GETing / to get a user org without token"
    response = mist_core.show_user_org(api_token='').get()
    assert_response_unauthorized(response)
    print "Success!!!!"


def test_002_show_user_org_with_token(cache, pretty_print, mist_core,
                                      valid_api_token):
    print "\n>>> GETing / to get a user org with token"
    response = mist_core.show_user_org(api_token=valid_api_token).get()
    assert_response_ok(response)
    rjson = json.loads(response.content)
    assert_is_not_none(rjson.get('id'),
                       "Did not get an id back in the response")
    cache.set('org/org_id', rjson['id'])
    print "Show owner's org: \n"
    pprint.pprint(response.json(), indent=3, stream=sys.stdout)
    print "Success!!!!"


def test_003_add_team(cache, pretty_print, mist_core,
                      valid_api_token):
    print "\n>>> POSTing /teams to add a team to org"
    org_id = cache.get('org/org_id','')
    response = mist_core.add_team(name='lala', description='kartoflen',
                                  org_id=org_id,
                                  api_token=valid_api_token).post()
    assert_response_ok(response)
    print "Show owner's team: \n"
    pprint.pprint(response.json(), indent=3, stream=sys.stdout)
    rjson = json.loads(response.content)
    assert_is_not_none(rjson.get('id'),
                       "Did not get an id back in the response")
    cache.set('team/team_id', rjson['id'])
    print "Success!!!"


def test_004_list_team(cache, pretty_print, mist_core,
                      valid_api_token):
    print "\n>>> GETing /teams to list an org's teams"
    org_id = cache.get('org/org_id','')
    response = mist_core.list_teams(org_id=org_id,
                                    api_token=valid_api_token).get()
    assert_response_ok(response)
    print "Show owner's teams: \n"
    pprint.pprint(response.json(), indent=3, stream=sys.stdout)
    print "Success!!!!"


def test_005_show_team(cache, pretty_print, mist_core,
                      valid_api_token):
    print "\n>>> GETing /team to show an org's team"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')
    response = mist_core.show_team(org_id=org_id, team_id=team_id,
                                    api_token=valid_api_token).get()
    assert_response_ok(response)
    print "Show owner's team: \n"
    pprint.pprint(response.json(), indent=3, stream=sys.stdout)
    print "Success!!!!"


def test_006_edit_team(cache, pretty_print, mist_core,
                      valid_api_token):
    print "\n>>> PUTing /team to edit an org's team"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')
    response = mist_core.edit_team(org_id=org_id, team_id=team_id,
                                   name='lala3', description='skata',
                                    api_token=valid_api_token).put()
    assert_response_ok(response)
    print "Show owner's team: \n"
    pprint.pprint(response.json(), indent=3, stream=sys.stdout)
    print "Success!!!!"


def test_007_invite_member_to_team(cache, pretty_print, mist_core,
                      valid_api_token):
    print "\n>>> POSTing /team_members to invite a new member to an org's team"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')
    email = 'pasta@yahoo.gr'
    response = mist_core.invite_member_to_team(org_id=org_id, team_id=team_id,
                                               email=email,
                                     api_token=valid_api_token).post()
    assert_response_ok(response)
    member_id = json.loads(response.content)
    assert_is_not_none(member_id,
                       "Did not get an id back in the response")
    cache.set('member/member_id', member_id)
    a = cache.get('member/member_id','')
    print a
    print "Success!!!!"


def test_008_delete_member_from_team(cache, pretty_print, mist_core,
                      valid_api_token):
    print "\n>>> Deleteing /team_members to delete a member from an org's team"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')
    user_id = cache.get('member/member_id','')

    response = mist_core.delete_member_from_team(org_id=org_id, team_id=team_id,
                                               user_id=user_id,
                                     api_token=valid_api_token).delete()
    assert_response_ok(response)
    print "Success!!!!"


def test_009_edit_team_policy_operator(cache, pretty_print,
                              mist_core, valid_api_token):
    print "\n>>> Posting /team_policy to edit team policy"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')

    policy_operator = "ALLOW"
    response = mist_core.edit_team_policy_operator(org_id=org_id,
                                    team_id=team_id,
                                    policy_operator=policy_operator,
                                    api_token=valid_api_token).post()
    assert_response_ok(response)
    print "Success!!!!"


def test_010_append_rule_to_policy(cache, pretty_print,
                              mist_core, valid_api_token):
    print "\n>>> Posting /policy_rules to append new rule to policy"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')
    response = mist_core.append_rule_to_policy(org_id=org_id, team_id=team_id,
                                          api_token=valid_api_token,
                                          operator="ALLOW", action="read",
                                          rtype="machine", rid=1,
                                          rtags={}).post()
    assert_response_ok(response)
    print "Success!!!!"


def test_011_insert_rule_to_policy(cache, pretty_print,
                              mist_core, valid_api_token):
    print "\n>>> Posting /policy_rules to append new rule to policy"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')
    response = mist_core.insert_rule_to_policy(org_id=org_id, team_id=team_id,
                                          api_token=valid_api_token,
                                          operator="ALLOW", action="read",
                                          rtype="machine", rid=2,
                                          rtags={}, index_id=0).post()
    assert_response_ok(response)
    print "Success!!!!"


def test_012_edit_rule_to_policy(cache, pretty_print,
                              mist_core, valid_api_token):
    print "\n>>> Posting /policy_rules to append new rule to policy"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')
    response = mist_core.edit_rule_to_policy(org_id=org_id, team_id=team_id,
                                          api_token=valid_api_token,
                                          operator="ALLOW", action="read",
                                          rtype="machine", rid=3,
                                          rtags={}, index_id=0).put()
    assert_response_ok(response)
    print "Success!!!!"


def test_013_list_policy(cache, pretty_print, mist_core, valid_api_token):
    print "\n>>> Getting /team_policy to list teams policy"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')
    response = mist_core.list_team_policy(org_id=org_id, team_id=team_id,
                                          api_token=valid_api_token).get()
    assert_response_ok(response)
    print "Success!!!!"


def test_014_delete_rule_from_policy(cache, pretty_print, mist_core,
                                     valid_api_token):
    print "\n>>> Deleting /policy_rules to append new rule to policy"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')
    response = mist_core.delete_rule_from_policy(org_id=org_id, team_id=team_id,
                                                 api_token=valid_api_token,
                                                 index_id=1).delete()
    assert_response_ok(response)
    print "Success!!!!"


def test_015_delete_team(cache, pretty_print, mist_core,
                      valid_api_token):
    print "\n>>> DELETEing /team to delete an org's team"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')
    response = mist_core.delete_team(org_id=org_id, team_id=team_id,
                                     api_token=valid_api_token).delete()
    assert_response_ok(response)
    print "Success!!!!"


# def test_012_patch_rule_to_policy(cache, pretty_print,
#                               mist_core, valid_api_token):
#     print "\n>>> Posting /policy_rules to append new rule to policy"
#     org_id = cache.get('org/org_id','')
#     team_id = cache.get('team/team_id','')
#     response = mist_core.insert_rule_to_policy(org_id=org_id, team_id=team_id,
#                                           api_token=valid_api_token,
#                                           operator="ALLOW", action="read",
#                                           rtype="Machine", rid="",
#                                           rtag="", index_id=0, pos=1).patch()
#     assert_response_ok(response)
#     print "Success!!!!"
