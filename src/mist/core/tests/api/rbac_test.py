import sys
import json
import pprint
import random
import string
import pytest

from mist.io.tests.api.utils import *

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


#############################################################################
# Unit testing
#############################################################################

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

    response = mist_core.list_teams(org_id=cache.get('org/org_id', ''),
                                    api_token=valid_api_token).get()
    assert_response_ok(response)
    teams_list = json.loads(response.content)
    for t in teams_list:
        cache.set('team/team_id', t['id'])
        team_id = cache.get('team/team_id', '')
        break
    print "Success!!!!"


def test_0021_add_team_without_name(cache, pretty_print, mist_core,
                      valid_api_token):
    print "\n>>> POSTing /teams to add a team to org"
    org_id = cache.get('org/org_id','')
    response = mist_core.add_team(name='', description='',
                                  org_id=org_id,
                                  api_token=valid_api_token).post()
    assert_response_bad_request(response)

    print "Success!!!"


def test_0041_list_team_with_wrong_org_id(cache, pretty_print, mist_core,
                      valid_api_token):
    print "\n>>> GETing /teams to list an org's teams with wrong id"
    org_id = cache.get('org/org_id','')[:-2]
    response = mist_core.list_teams(org_id=org_id,
                                    api_token=valid_api_token).get()
    assert_response_unauthorized(response)
    print "Success!!!!"


def test_0051_show_team_with_wrong_org_id(cache, pretty_print, mist_core,
                      valid_api_token):

    print "\n>>> GETing /team to show an org's team"
    org_id = cache.get('org/org_id','')[:-2]
    team_id = cache.get('team/team_id','')
    response = mist_core.show_team(org_id=org_id,
                                   team_id=team_id,
                                    api_token=valid_api_token).get()
    assert_response_unauthorized(response)
    print "Success!!!!"


def test_005_show_team_with_wrong_team_id(cache, pretty_print, mist_core,
                      valid_api_token):
    print "\n>>> GETing /team to show an org's team"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')[:-2]
    response = mist_core.show_team(org_id=org_id,
                                   team_id=team_id,
                                    api_token=valid_api_token).get()
    assert_response_not_found(response)
    print "Success!!!!"


def test_0061_edit_team_with_wrong_org_id(cache, pretty_print, mist_core,
                      valid_api_token):
    print "\n>>> PUTing /team to edit an org's team"
    org_id = cache.get('org/org_id','')[:-2]
    team_id = cache.get('team/team_id','')
    response = mist_core.edit_team(org_id=org_id,
                                   team_id=team_id,
                                   name='lala3', description='skata',
                                    api_token=valid_api_token).put()
    assert_response_unauthorized(response)
    print "Success!!!!"


def test_0062_edit_team_with_wrong_team_id(cache, pretty_print, mist_core,
                      valid_api_token):
    print "\n>>> PUTing /team to edit an org's team"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')[:-2]
    response = mist_core.edit_team(org_id=org_id,
                                   team_id=team_id,
                                   name='lala3', description='skata',
                                    api_token=valid_api_token).put()
    assert_response_not_found(response)
    print "Success!!!!"


def test_0071_invite_member_to_team_with_wrong_org_id(cache, pretty_print, mist_core,
                      valid_api_token):
    print "\n>>> POSTing /team_members to invite a new member to an org's team"
    org_id = cache.get('org/org_id','')[:-2]
    team_id = cache.get('team/team_id','')
    email = 'sag@yahoo.gr'
    response = mist_core.\
        invite_member_to_team(org_id=org_id,
                                               team_id=team_id,
                                               email=email,
                                     api_token=valid_api_token).post()
    assert_response_unauthorized(response)
    print "Success!!!!"


def test_0072_invite_member_to_team_with_wrong_team_id(cache, pretty_print, mist_core,
                      valid_api_token):
    print "\n>>> POSTing /team_members to invite a new member to an org's team"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')[:-2]
    email = 'sag@yahoo.gr'
    response = mist_core.\
        invite_member_to_team(org_id=org_id,
                              team_id=team_id,
                              email=email, api_token=valid_api_token).post()
    assert_response_not_found(response)
    print "Success!!!!"


def test_0073_invite_member_to_team_without_mail(cache, pretty_print, mist_core,
                      valid_api_token):
    print "\n>>> POSTing /team_members to invite a new member to an org's team"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')
    email = ''
    response = mist_core.invite_member_to_team(org_id=org_id, team_id=team_id,
                                               email=email,
                                     api_token=valid_api_token).post()
    assert_response_bad_request(response)
    print "Success!!!!"


def test_0081_delete_member_from_team_with_wrong_org_id(cache,
                                                        pretty_print, mist_core,
                      valid_api_token):
    print "\n>>> Deleteing /team_members to delete a member from an org's team"
    org_id = cache.get('org/org_id','')[:-2]
    team_id = cache.get('team/team_id','')
    user_id = cache.get('member/member_id','')

    response = mist_core.delete_member_from_team(org_id=org_id, team_id=team_id,
                                               user_id=user_id,
                                     api_token=valid_api_token).delete()
    assert_response_unauthorized(response)
    print "Success!!!!"


def test_0082_delete_member_from_team_with_wrong_team_id(cache,
                                                         pretty_print, mist_core,
                      valid_api_token):
    print "\n>>> Deleteing /team_members to delete a member from an org's team"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')[:-2]
    user_id = cache.get('member/member_id','')

    response = mist_core.delete_member_from_team(org_id=org_id, team_id=team_id,
                                               user_id=user_id,
                                     api_token=valid_api_token).delete()
    assert_response_not_found(response)
    print "Success!!!!"


def test_0083_delete_member_from_team_with_wrong_user_id(cache,
                                                         pretty_print, mist_core,
                      valid_api_token):
    print "\n>>> Deleteing /team_members to delete a member from an org's team"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')
    user_id = cache.get('member/member_id','')[:-2]

    response = mist_core.delete_member_from_team(org_id=org_id, team_id=team_id,
                                               user_id=user_id,
                                     api_token=valid_api_token).delete()
    assert_response_not_found(response)
    print "Success!!!!"


def test_0091_edit_team_policy_operator_with_wrong_org_id(cache, pretty_print,
                              mist_core, valid_api_token):
    print "\n>>> Posting /team_policy to edit team policy"
    org_id = cache.get('org/org_id','')[:-2]
    team_id = cache.get('team/team_id','')

    policy_operator = "ALLOW"
    response = mist_core.edit_team_policy_operator(org_id=org_id,
                                    team_id=team_id,
                                    policy_operator=policy_operator,
                                    api_token=valid_api_token).post()
    assert_response_unauthorized(response)
    print "Success!!!!"


def test_0092_edit_team_policy_operator_with_wrong_team_id(cache, pretty_print,
                              mist_core, valid_api_token):
    print "\n>>> Posting /team_policy to edit team policy"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')[:-2]

    policy_operator = "ALLOW"
    response = mist_core.edit_team_policy_operator(org_id=org_id,
                                    team_id=team_id,
                                    policy_operator=policy_operator,
                                    api_token=valid_api_token).post()
    assert_response_not_found(response)
    print "Success!!!!"


def test_0093_edit_team_policy_operator_without_operator(cache, pretty_print,
                              mist_core, valid_api_token):
    print "\n>>> Posting /team_policy to edit team policy"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')

    policy_operator = ""
    response = mist_core.edit_team_policy_operator(org_id=org_id,
                                    team_id=team_id,
                                    policy_operator=policy_operator,
                                    api_token=valid_api_token).post()
    assert_response_bad_request(response)
    print "Success!!!!"


def test_0101_append_rule_to_policy_with_wrong_org_id(cache, pretty_print,
                              mist_core, valid_api_token):
    print "\n>>> Posting /policy_rules to append new rule to policy"
    org_id = cache.get('org/org_id','')[:-2]
    team_id = cache.get('team/team_id','')
    response = mist_core.append_rule_to_policy(org_id=org_id, team_id=team_id,
                                          api_token=valid_api_token,
                                          operator="ALLOW", action="read",
                                          rtype="key",
                                          rid='8b0f8f219873405abd777e9ff21f47ca',
                                          rtags={}).post()
    assert_response_unauthorized(response)
    print "Success!!!!"


def test_0102_append_rule_to_policy_with_wrong_team_id(cache, pretty_print,
                              mist_core, valid_api_token):
    print "\n>>> Posting /policy_rules to append new rule to policy"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')[:-2]
    response = mist_core.append_rule_to_policy(org_id=org_id, team_id=team_id,
                                          api_token=valid_api_token,
                                          operator="ALLOW", action="read",
                                          rtype="key",
                                          rid='8b0f8f219873405abd777e9ff21f47ca',
                                          rtags={}).post()
    assert_response_not_found(response)
    print "Success!!!!"


def test_0103_append_rule_to_policy_without_operator(cache, pretty_print,
                              mist_core, valid_api_token):
    print "\n>>> Posting /policy_rules to append new rule to policy"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')
    response = mist_core.append_rule_to_policy(org_id=org_id, team_id=team_id,
                                          api_token=valid_api_token,
                                          operator="", action="read",
                                          rtype="key",
                                          rid='8b0f8f219873405abd777e9ff21f47ca',
                                          rtags={}).post()
    assert_response_bad_request(response)
    print "Success!!!!"


def test_0104_append_rule_to_policy_with_wrong_action(cache, pretty_print,
                              mist_core, valid_api_token):
    print "\n>>> Posting /policy_rules to append new rule to policy"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')
    response = mist_core.append_rule_to_policy(org_id=org_id, team_id=team_id,
                                          api_token=valid_api_token,
                                          operator="ALLOW", action="try",
                                          rtype="key",
                                          rid='8b0f8f219873405abd777e9ff21f47ca',
                                          rtags={}).post()
    assert_response_bad_request(response)
    print "Success!!!!"


def test_0105_append_rule_to_policy_with_wrong_rtype(cache, pretty_print,
                              mist_core, valid_api_token):
    print "\n>>> Posting /policy_rules to append new rule to policy"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')
    response = mist_core.append_rule_to_policy(org_id=org_id, team_id=team_id,
                                          api_token=valid_api_token,
                                          operator="ALLOW", action="read",
                                          rtype="pc",
                                          rid='8b0f8f219873405abd777e9ff21f47ca',
                                          rtags={}).post()
    assert_response_bad_request(response)
    print "Success!!!!"


def test_0106_append_rule_to_policy_with_wrong_rid(cache, pretty_print,
                              mist_core, valid_api_token):
    print "\n>>> Posting /policy_rules to append new rule to policy"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')
    response = mist_core.\
        append_rule_to_policy(org_id=org_id, team_id=team_id,
                                api_token=valid_api_token,
                                operator="ALLOW", action="read",
                                rtype="key",
                                rid='8b0f8f219873405abd777e9ff21f47ca'[:-2],
                                rtags={}).post()
    assert_response_not_found(response)
    print "Success!!!!"




def test_0111_insert_rule_to_policy_with_wrong_index_id(cache, pretty_print,
                              mist_core, valid_api_token):
    print "\n>>> Posting /policy_rules to append new rule to policy"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')
    response = mist_core.insert_rule_to_policy(org_id=org_id, team_id=team_id,
                                          api_token=valid_api_token,
                                          operator="ALLOW", action="read",
                                          rtype="key",
                                          rid='8b0f8f219873405abd777e9ff21f47ca',
                                          rtags={}, index_id=10).post()
    assert_response_bad_request(response)
    print "Success!!!!"


def test_012_edit_rule_to_policy_with_wrong_index_id(cache, pretty_print,
                              mist_core, valid_api_token):
    print "\n>>> Posting /policy_rules to append new rule to policy"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')
    response = mist_core.edit_rule_to_policy(org_id=org_id, team_id=team_id,
                                          api_token=valid_api_token,
                                          operator="ALLOW", action="read",
                                          rtype="key",
                                          rid='8b0f8f219873405abd777e9ff21f47ca',
                                          rtags={}, index_id=10).put()
    assert_response_bad_request(response)
    print "Success!!!!"


def test_014_delete_rule_from_policy(cache, pretty_print, mist_core,
                                     valid_api_token):
    print "\n>>> Deleting /policy_rules to append new rule to policy"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')
    response = mist_core.delete_rule_from_policy(org_id=org_id, team_id=team_id,
                                                 api_token=valid_api_token,
                                                 index_id=10).delete()
    assert_response_bad_request(response)
    print "Success!!!!"


def test_015_edit_team_policy(cache, pretty_print, mist_core, valid_api_token):
    print "\n>>> Puting /team_policy to save whole policy"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')

    policy=[]

    response = mist_core.edit_team_policy(org_id=org_id, team_id=team_id,
                                                 api_token=valid_api_token,
                                          policy=policy).put()
    assert_response_bad_request(response)
    print "Success!!!!"


def test_0151_edit_team_policy_without_policy_operator(cache, pretty_print,
                                                       mist_core,
                                                       valid_api_token):
    print "\n>>> Puting /team_policy to save whole policy"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')

    policy={"operator":"","rules":[
    {"operator":"ALLOW","action":"add","rtype":"cloud",
     "rid":"17a6e656597d44cdb690d5a7e31ec88c","rtags":{}},
    {"operator":"ALLOW","action":"read","rtype":"cloud",
     "rid":"17a6e656597d44cdb690d5a7e31ec88c","rtags":{}}
    ]}

    response = mist_core.edit_team_policy(org_id=org_id, team_id=team_id,
                                                 api_token=valid_api_token,
                                          policy=policy).put()
    assert_response_bad_request(response)
    print "Success!!!!"


def test_0152_edit_team_policy_with_wrong_action(cache, pretty_print,
                                                 mist_core, valid_api_token):
    print "\n>>> Puting /team_policy to save whole policy"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')

    policy={"operator":"","rules":[
    {"operator":"ALLOW","action":"bla","rtype":"cloud",
     "rid":"17a6e656597d44cdb690d5a7e31ec88c","rtags":{}}
    ]}

    response = mist_core.edit_team_policy(org_id=org_id, team_id=team_id,
                                                 api_token=valid_api_token,
                                          policy=policy).put()
    assert_response_bad_request(response)
    print "Success!!!!"


def test_0153_edit_team_policy_with_wrong_rtype(cache, pretty_print, mist_core,
                                                valid_api_token):
    print "\n>>> Puting /team_policy to save whole policy"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')

    policy={"operator":"","rules":[
    {"operator":"ALLOW","action":"read","rtype":"bla",
     "rid":"17a6e656597d44cdb690d5a7e31ec88c","rtags":{}}
    ]}

    response = mist_core.edit_team_policy(org_id=org_id, team_id=team_id,
                                                 api_token=valid_api_token,
                                          policy=policy).put()
    assert_response_bad_request(response)
    print "Success!!!!"


def test_0153_edit_team_policy_with_wrong_rid(cache, pretty_print, mist_core,
                                              valid_api_token):
    print "\n>>> Puting /team_policy to save whole policy"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')

    policy={"operator":"ALLOW","rules":[
    {"operator":"ALLOW","action":"read","rtype":"bla",
     "rid":"17a6e656597d44cdb690d5a7e31ec88c"[:-2],"rtags":{}}
    ]}

    response = mist_core.edit_team_policy(org_id=org_id, team_id=team_id,
                                                 api_token=valid_api_token,
                                          policy=policy).put()
    assert_response_bad_request(response)
    print "Success!!!!"


def test_0153_edit_team_policy_without_rid_rtags(cache, pretty_print,
                                                 mist_core, valid_api_token):
    print "\n>>> Puting /team_policy to save whole policy"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')

    policy={"operator":"ALLOW","rules":[
    {"operator":"ALLOW","action":"read","rtype":"bla",
     "rid":"","rtags":{}}
    ]}

    response = mist_core.edit_team_policy(org_id=org_id, team_id=team_id,
                                                 api_token=valid_api_token,
                                          policy=policy).put()
    assert_response_bad_request(response)
    print "Success!!!!"


def test_016_delete_team_with_wrong_team_id(cache, pretty_print, mist_core,
                      valid_api_token):
    print "\n>>> DELETEing /team to delete an org's team"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')[:-2]
    response = mist_core.delete_team(org_id=org_id, team_id=team_id,
                                     api_token=valid_api_token).delete()
    assert_response_not_found(response)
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


##############################################################################
#Scenarios
##############################################################################
def test_0001_show_user_org_with_token(cache, pretty_print, mist_core,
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


def test_002_list_team(cache, pretty_print, mist_core,
                      valid_api_token):
    print "\n>>> GETing /teams to list an org's teams"
    org_id = cache.get('org/org_id','')
    response = mist_core.list_teams(org_id=org_id,
                                    api_token=valid_api_token).get()
    assert_response_ok(response)
    print "Show owner's teams: \n"
    pprint.pprint(response.json(), indent=3, stream=sys.stdout)
    print "Success!!!!"


def test_004_add_team(cache, pretty_print, mist_core,
                      valid_api_token):
    print "\n>>> POSTing /teams to add a team to org"
    org_id = cache.get('org/org_id','')

    response = mist_core.list_teams(org_id=org_id,
                                    api_token=valid_api_token).get()
    assert_response_ok(response)
    teams_list = json.loads(response.content)


    cache.set('team_tests/team_name',
                  get_random_team_name(teams_list))
    response = mist_core.add_team(name=cache.get('team_tests/team_name',''),
                                  description='description',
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


def test_003_show_team(cache, pretty_print, mist_core,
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

    response = mist_core.list_teams(org_id=org_id,
                                    api_token=valid_api_token).get()
    assert_response_ok(response)
    teams_list = json.loads(response.content)

    cache.set('team_tests/team_name',
                  get_random_team_name(teams_list))
    response = mist_core.edit_team(org_id=org_id, team_id=team_id,
                                   name=cache.get('team_tests/team_name',''),
                                   description='description2',
                                   api_token=valid_api_token).put()
    assert_response_ok(response)
    print "Show owner's team: \n"
    pprint.pprint(response.json(), indent=3, stream=sys.stdout)
    print "Success!!!!"


# def test_007_invite_member_to_team(cache, pretty_print, mist_core,
#                       valid_api_token):
#     print "\n>>> POSTing /team_members to invite a new member to an org's team"
#     org_id = cache.get('org/org_id','')
#     team_id = cache.get('team/team_id','')
#     email = 'sag@yahoo.gr'
#     response = mist_core.invite_member_to_team(org_id=org_id, team_id=team_id,
#                                                email=email,
#                                      api_token=valid_api_token).post()
#     assert_response_ok(response)
#     member_id = json.loads(response.content)
#     assert_is_not_none(member_id,
#                        "Did not get an id back in the response")
#     cache.set('member/member_id', member_id)
#     a = cache.get('member/member_id','')
#     print a
#     print "Success!!!!"
#
#
# def test_008_delete_member_from_team(cache, pretty_print, mist_core,
#                       valid_api_token):
#     print "\n>>> Deleteing /team_members to delete a member from an org's team"
#     org_id = cache.get('org/org_id','')
#     team_id = cache.get('team/team_id','')
#     user_id = cache.get('member/member_id','')
#
#     response = mist_core.delete_member_from_team(org_id=org_id, team_id=team_id,
#                                                user_id=user_id,
#                                      api_token=valid_api_token).delete()
#     assert_response_ok(response)
#     print "Success!!!!"


def test_009_edit_team_policy_operator(cache, pretty_print,
                              mist_core, valid_api_token):
    print "\n>>> Posting /team_policy to edit team policy"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')

    policy_operator = random.choice(["ALLOW","DENY"])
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
    response = mist_core.list_keys(api_token=valid_api_token).get()
    assert_response_ok(response)
    keys_list = json.loads(response.content)
    for k in keys_list:
        cache.set('key/key_id', k['_real_id'])
        key_rid = cache.get('key/key_id', '')

        break

    response = mist_core.append_rule_to_policy(org_id=org_id, team_id=team_id,
                                          api_token=valid_api_token,
                                          operator="ALLOW", action="read",
                                          rtype="key", rid=key_rid,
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
                                          rtype="key",
                                          rid=cache.get('key/key_id', ''),
                                          rtags={}, index_id=1).post()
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
                                          rtype="key",
                                          rid=cache.get('key/key_id', ''),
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


def test_015_edit_team_policy(cache, pretty_print, mist_core, valid_api_token):
    print "\n>>> Puting /team_policy to save whole policy"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')

    response = mist_core.list_scripts(api_token=valid_api_token).get()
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
                                                 api_token=valid_api_token,
                                          policy=policy).put()
    assert_response_ok(response)
    print "Success!!!!"


def test_016_delete_team(cache, pretty_print, mist_core,
                      valid_api_token):
    print "\n>>> DELETEing /team to delete an org's team"
    org_id = cache.get('org/org_id','')
    team_id = cache.get('team/team_id','')
    response = mist_core.delete_team(org_id=org_id, team_id=team_id,
                                     api_token=valid_api_token).delete()
    assert_response_ok(response)
    print "Success!!!!"
