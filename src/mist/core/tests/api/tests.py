import sys
import json
import pprint
import requests
import collections

from time import sleep
from mist.core.helpers import user_from_email
from mist.core.tests.api.core import MistCoreApi
from mist.core.helpers import get_secure_rand_token
from mist.core.auth.models import ApiToken
from unittest import FunctionTestCase, TestCase, skip, TextTestRunner, \
    TestSuite, makeSuite

from mist.core.auth import oidstore
from mist.core.tests.api.openidstoretest import testStore

from mist.core.tests.gui.features.steps.user_access import given_user

try:
    from mist.io.tests.settings import CREDENTIALS, LOCAL, DEBUG, BASE_DIR, \
        MIST_URL, NAME, EMAIL, PASSWORD1, PASSWORD2, MAIL_PATH, \
        DUMMY_USER_DB_CHECK, BROWSER_FLAVOR, \
        GOOGLE_TEST_EMAIL, GOOGLE_TEST_PASSWORD, \
        GITHUB_TEST_EMAIL, GITHUB_TEST_PASSWORD, \
        EXPIRES, SCRIPT_ID, MACHINES_PER_CLOUD, MACHINES_PER_CLOUD_1
except ImportError:
    pass


class MistCoreApiTokenTests(TestCase):

    @classmethod
    def setUpClass(cls):
        fp = open('api_tests_temp.json', 'w')
        json.dump({}, fp)
        fp.close()

    def setUp(self):
        fp = open('api_tests_temp.json', 'r')
        self.context = json.load(fp)
        fp.close()
        self.core = MistCoreApi(MIST_URL)

    def tearDown(self):
        fp = open('api_tests_temp.json', 'w')
        json.dump(self.context, fp)
        fp.close()

    def test_001_getApiToken(self):
        print "\n============================================================"
        print "\n>>>  POSTing /auth to get a token with empty creds:"
        response = self.core.check_auth(email='', password='').post()

        self.assertEqual(response.status_code,
                         requests.codes.bad_request,
                         msg=response.content)

        print "Success!!!"
        print "\n============================================================"
        print "\n>>>  POSTing /auth to get a token with no password:"
        response = self.core.check_auth(email=EMAIL, password='').post()

        self.assertEqual(response.status_code,
                         requests.codes.bad_request,
                         msg=response.content)

        print "Success!!!"
        print "\n============================================================"
        print "\n>>>  POSTing /auth to get a token with good creds but wrong ttl:"
        response = self.core.check_auth(email=EMAIL, password=PASSWORD1, ttl='bla').post()

        self.assertEqual(response.status_code,
                         requests.codes.bad_request,
                         msg=response.content)

        print "Success!!!"
        print "\n============================================================"
        print "\n>>>  POSTing /auth to get a token with good creds but " \
              "wrong ttl:"
        response = self.core.check_auth(email=EMAIL, password=PASSWORD1, ttl='10a').post()

        self.assertEqual(response.status_code,
                         requests.codes.bad_request,
                         msg=response.content)

        print "Success!!!"
        print "\n>>>  POSTing /auth to get a token with correct creds:"

        response = self.core.check_auth(email=EMAIL, password=PASSWORD1).post()

        self.assertEqual(response.status_code, requests.codes.ok,
                         msg=response.content)

        self.context['api_token'] = response.json().get('token', None)
        self.context['api_token_name'] = response.json().get('name', None)
        self.context['api_token_id'] = response.json().get('id', None)

        self.assertIsNotNone(self.context['api_token'],
                             "Did not get an api token "
                             "back in the response")
        self.assertIsNotNone(self.context['api_token_name'],
                             "Did not get the api "
                             "token name in the "
                             "response")

        print "Got api token: %s" % self.context['api_token']
        print "Got api token name: %s" % self.context['api_token_name']
        print "Got api token id: %s" % self.context['api_token_id']
        print "Success!!!!"
        print "============================================================"

    def test_002_confirmApiToken(self):
        print "\n============================================================"
        print "\n>>>  POSTing /ping again to see if my token is recognized:"

        response = self.core.ping(api_token=self.context['api_token']).post()

        self.assertEqual(response.status_code, requests.codes.ok,
                         msg=response.content)

        email = response.json().get('hello', None)

        self.assertEqual(email, EMAIL, msg=response.content)
        print "Success!!!!"
        print "============================================================"

    def test_003_confirmSameNameTokenException(self):
        print "\n============================================================"
        print "\n>>>  POSTing /tokens to see that there cannot be a second " \
              "token with same name as the one i got:"

        response = self.core.check_auth(EMAIL, PASSWORD1,
                                        api_token_name=self.context[
                                            'api_token_name']).post()
        self.assertEqual(response.status_code,
                         requests.codes.conflict,
                         msg=response.content)
        print "Success!!!!"
        print "============================================================"

    def test_004_listApiTokens(self):
        print "\n============================================================"
        print "\n>>>  GETing /tokens to get a list of all ApiTokens"

        response = self.core.list_tokens(self.context['api_token']).get()

        self.assertEqual(response.status_code, requests.codes.ok)

        print "Got a list of tokens: \n"
        pprint.pprint(response.json(), indent=3, stream=sys.stdout)

        tokens = json.loads(response.content)
        for token in tokens:
            if token['name'] == self.context['api_token_name']:
                my_token = token
                break

        self.assertIsNotNone(my_token, "Token was not present in the list "
                                       "of tokens returned")
        print "And my token is in that list"
        print "Success!!!!"
        print "============================================================"

    def test_005_createAShortLivedApiToken(self):
        print "\n============================================================"
        print "\n>>>  POSTing /tokens to create another short lived ApiToken"
        response = self.core.create_token(email=EMAIL, password=PASSWORD1,
                                          api_token=self.context['api_token'],
                                          ttl=10).post()
        self.assertEqual(response.status_code, requests.codes.ok)

        new_token = dict()
        new_token['api_token'] = response.json().get('token', None)
        new_token['api_token_name'] = response.json().get('name', None)
        new_token['api_token_id'] = response.json().get('id', None)

        self.assertIsNotNone(new_token['api_token'])
        self.assertIsNotNone(new_token['api_token_id'])
        self.assertIsNotNone(new_token['api_token_name'])

        print "\n>>>  POSTing /ping to see that new token works fine"
        response = self.core.ping(api_token=new_token['api_token']).post()

        self.assertEqual(response.status_code, requests.codes.ok)
        self.assertEqual(EMAIL, response.json().get('hello'))

        print "\n>>>  Sleeping for 10 secs"
        for _ in range(10):
            sleep(1)
            sys.stdout.write('.')
            sys.stdout.flush()
        print "\n>>>  POSTing /ping to see that new token is invalid"
        response = self.core.ping(api_token=new_token['api_token']).post()
        self.assertEqual(response.status_code,
                         requests.codes.unauthorized)

        self.context['second_api_token_id'] = new_token['api_token_id']
        print "Success!!!!"
        print "============================================================"

    def test_006_failRevokeShortLivedApiToken(self):
        print "\n============================================================"
        print "\n>>>  DELETEing /tokens for second ApiToken i got"
        response = self.core.revoke_token(api_token=self.context['api_token'],
                                          api_token_id=self.context['second_api_token_id']).delete()

        self.assertEqual(response.status_code, requests.codes.ok)
        print "Response was %s" % response.content
        print "Success!!!!"
        print "============================================================"

    def test_007_checkAuthWithWrongToken(self):
        print "\n============================================================"
        print "\n>>>  POSTing /auth with wrong token but correct creds"
        response = self.core.check_auth(email=EMAIL, password=PASSWORD1, ttl=10,
                                        api_token=self.context['api_token'][:-2]).post()

        self.assertEqual(response.status_code, requests.codes.ok)
        print "Response was %s" % response.content
        print "Success!!!!"
        print "============================================================"

    def test_008_testSu(self):
        print "\n============================================================"
        print "\n>>>  POSTing /su with api token. Should get forbidden error"
        response = self.core.su(api_token=self.context['api_token']).get()

        self.assertEqual(response.status_code, requests.codes.forbidden)
        print "Response was %s" % response.content
        print "Success!!!!"
        print "============================================================"

    def test_009_testApiTokenCreationForOauthUser(self):
        print "\n============================================================"
        print "\n>>>  Removing password from user %s" % EMAIL
        user = user_from_email(EMAIL)
        with user.lock_n_load():
            user.password = ''
            user.save()

        print "\n>>>  POSTing /auth with password. Should fail"
        response = self.core.check_auth(email=EMAIL, password=PASSWORD1,
                                        ttl=10).post()

        self.assertEqual(response.status_code, requests.codes.bad_request)

        print "Success!!!!"
        print "============================================================"
        print "\n>>>  POSTing /auth with no password and no api token. Should "\
              "fail"
        response = self.core.check_auth(email=EMAIL, password='',
                                        ttl=10).post()

        self.assertEqual(response.status_code, requests.codes.bad_request)
        print "Success!!!!"
        print "============================================================"
        print "\n>>>  POSTing /auth with no password and api token. Should fail"
        response = self.core.check_auth(email=EMAIL, password='',
                                        api_token=self.context['api_token'],
                                        ttl=10).post()

        self.assertEqual(response.status_code, requests.codes.bad_request)
        print "Success!!!!"
        print "============================================================"

    def test_010_testListSupportedProviders(self):
        print "\n>>>  GETing /providers for a list of supported providers"
        response = self.core.supported_providers(api_token=self.context['api_token']).get()

        self.assertEqual(response.status_code, requests.codes.ok)

        print "Success!!!!"
        print "============================================================"
        print "\n>>>  GETing /providers for a list of supported providers with"\
              " wrong token"
        response = self.core.supported_providers(api_token=self.context['api_token'][2:]).get()

        self.assertEqual(response.status_code, requests.codes.ok)

        print "Success!!!!"
        print "============================================================"

    def test_011_revokeApiToken(self):
        print "\n>>>  DELETEing /tokens for original ApiToken i got"

        response = self.core.revoke_token(api_token=self.context['api_token'],
                                          api_token_id=self.context['api_token_id']).delete()

        self.assertEqual(response.status_code, requests.codes.ok)
        print "Success!!!!"
        print "============================================================"

    def test_012_failCreateTokenWithRevokedApiToken(self):
        print "\n============================================================"
        print "\n>>>  POSTing /tokens to make sure that token has been revoked"

        response = self.core.create_token(email=EMAIL, password=PASSWORD1,
                                          api_token=self.context['api_token'],
                                          new_api_token_name='bla', ttl=0).post()

        self.assertEqual(response.status_code, requests.codes.unauthorized)
        print "Response was %s" % response.content
        print "Success!!!!"
        print "============================================================"

    def test_013_failListTokensWithRevokedApiToken(self):
        print "\n============================================================"
        print "\n>>>  GETing /tokens to make sure that i fail"
        response = self.core.list_tokens(api_token=self.context['api_token']).get()

        self.assertEqual(response.status_code, requests.codes.unauthorized)
        print "Response was %s" % response.content
        print "Success!!!!"
        print "============================================================"

    def test_014_failRevokeTokenWithRevokedApiToken(self):
        print "\n============================================================"
        print "\n>>>  DELETEing /tokens for revoked token"
        response = self.core.revoke_token(api_token=self.context['api_token'],
                                          api_token_id=self.context['api_token_id']).delete()

        self.assertEqual(response.status_code, requests.codes.unauthorized)
        print "Response was %s" % response.content
        print "Success!!!!"
        print "============================================================"

    def test_015_failRevokeTokenWithNoApiToken(self):
        print "\n============================================================"
        print "\n>>>  DELETEing /tokens for revoked token"
        response = self.core.revoke_token(api_token=self.context['api_token'],
                                          api_token_id=self.context['api_token_id']).delete()

        self.assertEqual(response.status_code, requests.codes.unauthorized)
        print "Response was %s" % response.content
        print "Success!!!!"
        print "============================================================"


class MistCoreApiTokenMigrationTests(TestCase):

    def test_001_simpleApiTokenTest(self):
        print "\n============================================================"
        print "\n>>> Fixing user in the database first"

        core = MistCoreApi(MIST_URL)
        mist_api_token = get_secure_rand_token()

        user = user_from_email(EMAIL)
        with user.lock_n_load():
            user.mist_api_token = mist_api_token
            user.save()

        mist_api_token_string = "mist_1 " + EMAIL + ":" + mist_api_token

        print "\n>>>  Pinging core with old api token"
        response = core.ping(mist_api_token_string).post()

        self.assertEqual(response.status_code, requests.codes.ok)

        token = ApiToken.objects.get(token=mist_api_token)

        if token.get_user().get_id() != user.get_id():
            raise ValueError('ApiToken user is different than the actual user')

        response = core.ping(mist_api_token_string).post()

        self.assertEqual(response.status_code, requests.codes.ok)

        print "Success!!!!"
        print "============================================================"

    def test_002_shortApiTokenTest(self):
        print "\n============================================================"
        print "\n>>> Fixing user in the database first with short token"

        core = MistCoreApi(MIST_URL)
        mist_api_token = get_secure_rand_token()[:-1]

        user = user_from_email(EMAIL)
        with user.lock_n_load():
            user.mist_api_token = mist_api_token
            user.save()

        mist_api_token_string = "mist_1 " + EMAIL + ":" + mist_api_token

        print "\n>>>  Pinging core with old api token"
        response = core.ping(mist_api_token_string).post()

        self.assertEqual(response.status_code, requests.codes.ok)

        token = ApiToken.objects.get(token='0' + mist_api_token)

        if token.get_user().get_id() != user.get_id():
            raise ValueError('ApiToken user is different than the actual user')

        print "Success!!!!"
        print "============================================================"


class MistCoreApiSchedulerTests(TestCase):

    @classmethod
    def setUpClass(cls):
        fp = open('api_tests_temp.json', 'w')
        json.dump({}, fp)
        fp.close()

    def setUp(self):
        fp = open('api_tests_temp.json', 'r')
        self.context = json.load(fp)
        fp.close()
        self.core = MistCoreApi(MIST_URL)

    def tearDown(self):
        fp = open('api_tests_temp.json', 'w')
        json.dump(self.context, fp)
        fp.close()

    def test_001_check_listCronjobs(self):
        print "============================================================"
        print "\n>>>  GETing /cronjobs to get a list of all cronjobs without token"
        response = self.core.list_cronjobs_entries(api_token='').get()

        self.assertEqual(response.status_code, 401, msg=response.content)

        print "Success!!!!"
        print "============================================================"
        print "\n>>>  GETing /cronjobs to get a list of all Cronjobs, but first get a token"
        response = self.core.check_auth(email=EMAIL, password=PASSWORD1).post()
        self.assertEqual(response.status_code, requests.codes.ok,
                         msg=response.content)
        self.context['token'] = response.json().get('token', None)

        response = self.core.list_cronjobs_entries(api_token=self.context['token']).get()
        self.assertEqual(response.status_code, requests.codes.ok, msg=response.content)

        print "Got a list of cronjobs: \n"
        pprint.pprint(response.json(), indent=3, stream=sys.stdout)

        print "Success!!!!"
        print "============================================================"

    def test_002_check_add_cronjob_entry(self):
        print "============================================================"
        print "\n>>>  POSTing /cronjobs to add a chronjob without name"
        entry = {"every": 5,"period": "minutes"}

        response = self.core.add_cronjob_entry(user=EMAIL, name=None,script_id=SCRIPT_ID,
                                               machines_per_cloud=MACHINES_PER_CLOUD,
                                               enabled=True, expires=EXPIRES,
                                               cronjob_type='interval',cronjob_entry=json.dumps(entry),
                                               api_token=self.context['token']).post()
        print(response.status_code)
        self.assertEqual(response.status_code,
                         requests.codes.bad_request,
                         msg=response.content)

        print "Success!!!"
        print "============================================================"
        print "\n>>>  POSTing /cronjobs to add a chronjob without cronjob_type"
        entry = {"every": 5,"period": "minutes"}

        response = self.core.add_cronjob_entry(user=EMAIL, name='check',script_id=SCRIPT_ID,
                                               machines_per_cloud=MACHINES_PER_CLOUD,
                                               enabled=True, expires=EXPIRES,
                                               cronjob_type='',cronjob_entry=json.dumps(entry),
                                               api_token=self.context['token']).post()
        print(response.status_code)
        self.assertEqual(response.status_code,
                         requests.codes.bad_request,
                         msg=response.content)

        print "Success!!!"
        print "============================================================"
        print "\n>>>  POSTing /cronjobs to add a chronjob with correct params, type interval"
        entry = {"every": 5,"period": "minutes"}

        response = self.core.add_cronjob_entry(user=EMAIL, name='check_add_interval',script_id=SCRIPT_ID,
                                               machines_per_cloud=MACHINES_PER_CLOUD,
                                               enabled=True, expires=EXPIRES,
                                               cronjob_type='interval',cronjob_entry=json.dumps(entry),
                                               api_token=self.context['token']).post()

        self.assertEqual(response.status_code,
                         requests.codes.ok,
                         msg=response.content)

        self.context['id_i'] = response.json().get('id', None)

        self.assertIsNotNone(self.context['id_i'],
                             "Did not get an id"
                             "back in the response")

        print('Response body')
        print(response.json())
        print "Got a cronjob id: %s" % self.context['id_i']
        print "Success!!!"
        print "============================================================"
        print "\n>>>  POSTing /cronjobs to add a chronjob with correct params, type crontab"
        entry = {'minute':'*/10'}

        response = self.core.add_cronjob_entry(user=EMAIL, name='check_add_cron',script_id=SCRIPT_ID,
                                               machines_per_cloud=MACHINES_PER_CLOUD,
                                               enabled=True, expires=EXPIRES,
                                               cronjob_type='crontab',cronjob_entry=json.dumps(entry),
                                               api_token=self.context['token']).post()

        self.assertEqual(response.status_code,
                         requests.codes.ok,
                         msg=response.content)

        self.context['id_c'] = response.json().get('id', None)

        self.assertIsNotNone(self.context['id_c'],
                             "Did not get an id"
                             "back in the response")

        print('Response body')
        print(response.json())
        print "Got a cronjob id: %s" % self.context['id_c']
        print "Success!!!"
        print "============================================================"
        print "\n>>>  POSTing /cronjobs to add a chronjob with correct params, type one-off"
        response = self.core.add_cronjob_entry(user=EMAIL, name='check_add_one_off',
                                               script_id=SCRIPT_ID,
                                               machines_per_cloud=MACHINES_PER_CLOUD,
                                               enabled=True,cronjob_type='one_off',
                                               cronjob_entry=EXPIRES,
                                               api_token=self.context['token']).post()

        self.assertEqual(response.status_code,
                         requests.codes.ok,
                         msg=response.content)

        self.context['id_o'] = response.json().get('id', None)

        self.assertIsNotNone(self.context['id_o'],
                             "Did not get an id"
                             "back in the response")

        print('Response body')
        print(response.json())
        print "Got a cronjob id: %s" % self.context['id_o']
        print "Success!!!"
        print "============================================================"
        print "\n>>>  POSTing /cronjobs to add a chronjob with correct params, for an action"
        response = self.core.add_cronjob_entry(user=EMAIL, name='check_add_action',
                                               action='reboot',
                                               machines_per_cloud=MACHINES_PER_CLOUD,
                                               enabled=True, cronjob_type='one_off',
                                               cronjob_entry=EXPIRES,
                                               api_token=self.context['token']).post()

        self.assertEqual(response.status_code,
                         requests.codes.ok,
                         msg=response.content)

        self.context['id_a'] = response.json().get('id', None)

        self.assertIsNotNone(self.context['id_o'],
                             "Did not get an id"
                             "back in the response")

        print('Response body')
        print(response.json())
        print "Got a cronjob id: %s" % self.context['id_a']
        print "Success!!!"

    def test_003_check_edit_cronjob_entry(self):
        print "============================================================"
        print "\n>>>  PUTing /cronjobs to edit a chronjob, interval--> crontab"
        entry = {'minute':'*/10','hour':'*/11'}

        response = self.core.edit_cronjob_entry(user=EMAIL, name='check_edit_to cron',
                                                script_id='99f87bf3928743ab8f7f2b27e651643b',
                                                machines_per_cloud=MACHINES_PER_CLOUD_1,
                                                enabled=True, expires='2016-2-20 16:20:00',
                                                cronjob_type='crontab', cronjob_entry=json.dumps(entry),
                                                cronjob_id=self.context['id_i'],
                                                api_token=self.context['token']).put()
        print(response)
        self.assertEqual(response.status_code,
                         requests.codes.ok,
                         msg=response.content)

        print('Response body')
        print(response.json())

        print "Success!!!"
        print "============================================================"
        print "\n>>>  PUTing /cronjobs to edit a chronjob, crontab--> one_off"
        response = self.core.edit_cronjob_entry(user=EMAIL, name='check_edit_one_off',
                                                script_id=SCRIPT_ID,
                                                machines_per_cloud=MACHINES_PER_CLOUD_1,
                                                enabled=True, cronjob_type='one_off',
                                                cronjob_entry=EXPIRES,
                                                cronjob_id=self.context['id_c'],
                                                api_token=self.context['token']).put()
        print(response)
        self.assertEqual(response.status_code,
                         requests.codes.ok,
                         msg=response.content)

        print('Response body')
        print(response.json())

        print "Success!!!"
        print "============================================================"
        print "\n>>>  PUTing /cronjobs to edit a chronjob, action--> script"
        response = self.core.edit_cronjob_entry(user=EMAIL, name='check_edit_script',
                                                script_id='99f87bf3928743ab8f7f2b27e651643b',
                                                machines_per_cloud= MACHINES_PER_CLOUD_1,
                                                enabled=True, cronjob_type='one_off',
                                                cronjob_entry=EXPIRES,
                                                cronjob_id=self.context['id_a'],
                                                api_token=self.context['token']).put()
        print(response)
        self.assertEqual(response.status_code,
                         requests.codes.ok,
                         msg=response.content)

        print('Response body')
        print(response.json())

        print "Success!!!"
        print "============================================================"

    def test_004_check_show_cronjob_entry(self):
        print "\n============================================================"
        print "\n>>>  GETing /cronjobs to show a cronjob with correct id"
        response = self.core.show_cronjobs_entry(cronjob_id=self.context['id_i'], api_token=self.context['token']).get()
        self.assertEqual(response.status_code, requests.codes.ok, msg=response.content)

        print "Got a cronjob with id: %s" % self.context['id_i']
        print('Response body')
        print(response.json())
        print "Success!!!!"
        print "============================================================"

    def test_005_check_delete_cronjob_entry(self):
        print "\n============================================================"
        print "\n>>>  DELETEing /clouds to delete a cloud with correct _id"
        response = self.core.delete_cronjob(cronjob_id=self.context['id_i'], api_token=self.context['token']).delete()

        self.assertEqual(response.status_code,
                         requests.codes.ok,
                         msg=response.content)
        response = self.core.delete_cronjob(cronjob_id=self.context['id_c'], api_token=self.context['token']).delete()

        self.assertEqual(response.status_code,
                         requests.codes.ok,
                         msg=response.content)
        response = self.core.delete_cronjob(cronjob_id=self.context['id_o'], api_token=self.context['token']).delete()

        self.assertEqual(response.status_code,
                         requests.codes.ok,
                         msg=response.content)

        response = self.core.delete_cronjob(cronjob_id=self.context['id_a'], api_token=self.context['token']).delete()

        self.assertEqual(response.status_code,
                         requests.codes.ok,
                         msg=response.content)

        print "Success!!!!"
        print "============================================================"


@skip
class RandomTokenGeneratorTest(TestCase):

    @staticmethod
    def hammingDistance(str1, str2):
        distance = 0
        for i in range(len(str1)):
            distance += 1 if str1[i] != str2[i] else 0
        return distance

    def testGenerator(self):
        print "\n============================================================"
        print "\n>>>  Starting test for token generator"
        num_of_tokens = 100000
        print "\n>>>  Producing %s tokens" % num_of_tokens
        tokens = [get_secure_rand_token() for _ in range(num_of_tokens)]
        min_hamming_distance = 48
        print "\n>>>  Making sure that Hamming distance between consecutive " \
              "tokens is at least %s" % min_hamming_distance
        for i in range(1, len(tokens)):
            if len(tokens[i]) != 64:
                raise ValueError('Length of token %s is not 64 but %s' % (tokens[i], len(tokens[i])))
            if self.hammingDistance(tokens[i-1], tokens[i]) < min_hamming_distance:
                raise ValueError

        print "\n>>>  Sorting tokens"
        tokens = sorted(tokens)
        min_hamming_distance = 45
        print "\n>>>  Making sure that Hamming distance between sorted " \
              "tokens is at least %s" % min_hamming_distance
        for i in range(1, len(tokens)):
            if self.hammingDistance(tokens[i-1], tokens[i]) < min_hamming_distance:
                raise ValueError


# @skip
# class TestClass(TestCase):
#     """
#     A basic TestClass for nose to find. The way that it works is like this:
#     Test scenarios are methods of the class beginning with 'test'. They are run
#     in alphabetical order, that's why we have to name them accordingly if we
#     want them to run in a particular order.
#
#     Special methods are the setUp(self) and tearDown(self).
#     setUp() initializes a state for the class test and is run before every test.
#     tearDown() is run every time a test is finished.
#
#     Comment: The reason we have ---> in the first line of every docstring is because
#     nosetests show the first line of the docstring for every test that has failed.
#     This makes it easier to understand where something has gone wrong.
#     """
    #
    # def setUp(self):
    #     """
    #     setUp() initializes the class's attributes before each test.
    #
    #     What it does actually is that it uses a yaml file to load all
    #     the variables/information that is stored there.
    #
    #     All vars is stored in the self.test_config dict. Every time
    #     a test is run the self.test_config dict is a replica of the
    #     yaml file.
    #     """
    #     # self.path = os.path.join(os.getcwd(), "src/mist/core/tests/apitests/tests_config.yaml")
    #     # config_file = open(self.path, 'r')
    #     # self.test_config = yaml.load(config_file) or {}
    #     # config_file.close()
    #     self.uri = MIST_URL
    #     self.username = NAME
    #     self.password = PASSWORD1
    #     self.context = {
    #         'cookie': '',
    #         'csrf': ''
    #     }
    #     # try:
    #     #     self.supported_providers = self.test_config['SUPPORTED_PROVIDERS']
    #     # except:
    #     #     self.supported_providers = []
    #
    # def tearDown(self):
    #     """
    #     This method is run every time a test is finished.
    #
    #     It is kind of a save_settings(method) and what it actually
    #     does is take the changes made to the self.test_cofig dict and
    #     save them to the yaml file.
    #
    #     """
    #
    #     class folded_unicode(unicode): pass
    #
    #     class literal_unicode(unicode): pass
    #
    #     def literal_unicode_representer(dumper, data):
    #         return dumper.represent_scalar(u'tag:yaml.org,2002:str', data,
    #                                        style='|')
    #
    #     def folded_unicode_representer(dumper, data):
    #         return dumper.represent_scalar(u'tag:yaml.org,2002:str', data,
    #                                        style='>')
    #
    #     def unicode_representer(dumper, uni):
    #         node = yaml.ScalarNode(tag=u'tag:yaml.org,2002:str', value=uni)
    #         return node
    #
    #     yaml.add_representer(unicode, unicode_representer)
    #     yaml.add_representer(literal_unicode, literal_unicode_representer)
    #
    # ##########################################################################
    # # Start with something simple. Do a login and logout with GET
    # ##########################################################################
    #
    # def test_001_login_get(self):
    #     print "\n>>>Trying to login with a GET:"
    #     response = login(self.uri, self.username, self.password).get()
    #     self.assertEqual(response.status_code, requests.codes.ok,
    #                      msg=response.content)
    #     self.context['cookie'] = response.headers.get('set-cookie')
    #     self.assertIsNotNone(self.context['cookie'], "Did not get a cookie back"
    #                                                  " in the response")
    #     self.context['csrf'] = response.content.partition('CSRF_TOKEN="')[2].partition('"')[0]
    #     # csrf_token = response.json()['csrf_token']
    #     print "Got cookie: %s" % self.context['cookie']
    #     print "Got csrf token: %s" % self.context['csrf']
    #
    # def test_002_logout_get(self):
    #     print "\n>>>Trying to logout with a GET:"
    #     import ipdb
    #     ipdb.set_trace()
    #     response = logout(self.uri, self.context['cookie'],
    #                       self.context['csrf']).get()
    #     self.assertEqual(response.status_code, requests.codes.ok,
    #                      msg=response.content)
    #     #response = login.login(self.uri, 'NNinjauser237@mist.io', 'NinjaPassword')


    ###########GETTING SUPPORTED PROVIDERS#####################
    #
    # def test_00_supported_providers(self):
    #     """
    #     This is the first thing that is run, cause a client would have to know
    #     the supported providers, the 'provider' and 'title' attributes.
    #
    #     We had no view in our API that would return all the supported providers,
    #     so a view '/providers' was made in views.py
    #     """
    #     print ">>>Getting supported providers:"
    #     self.test_config['SUPPORTED_PROVIDERS'] = \
    #         backends.supported_providers(self.uri, cookie=self.cookie,
    #                                      csrf=self.csrf)
    #     for provider in self.test_config['SUPPORTED_PROVIDERS']:
    #         print "Provider: %s --> Title: %s " % (provider['provider'], provider['title'])
    #
    # ###########BACKENDS ACTIONS ###############################
    #
    # def test_01_list_backends(self):
    #     """
    #     --> List Backends
    #     This one lists all of our backends and it is used every time
    #     we add or delete a backend in order to confirm our action and see
    #     if our information agrees with the information sent from the API
    #     """
    #     print "\n>>>List of Backends:"
    #     self.test_config['BACKENDS'] = \
    #         backends.list_backends(self.uri, cookie=self.cookie,
    #                                csrf=self.csrf) or {}
    #     for back in self.test_config['BACKENDS']:
    #         print back['title']
    #
    # def test_020_add_EC2_backend(self):
    #     """
    #     -->Add EC2 Backends
    #     Adds all EC2 Backends, if no EC2 creds are given in the yaml file it will
    #     print a Message and return True
    #     """
    #     providers = self.test_config['SUPPORTED_PROVIDERS']
    #     creds = self.credentials['EC2']
    #     apikey = creds['api_key']
    #     apisecret = creds['api_secret']
    #
    #     if not apikey or not apisecret:
    #         print "\n>>>Could not find credentials for EC2, will not add backend"
    #         return
    #
    #     for prov in providers:
    #         if "EC2 AP SOUTHEAST" in prov['title']:
    #             title = prov['title']
    #             provider = prov['provider']
    #             print "\n>>>Adding %s backend" % title
    #             backend = backends.add_backend(self.uri, title, provider,
    #                                            apikey, apisecret,
    #                                            cookie=self.cookie,
    #                                            csrf=self.csrf)
    #             self.test_config['BACKENDS'][backend['id']] = backend
    #             #TODO erase the break
    #             break
    #
    #     print"\nList all backends:"
    #     for back in backends.list_backends(self.uri, cookie=self.cookie,
    #                                        csrf=self.csrf):
    #         print back['title']
    #
    # def test_021_add_Rackspace_backend(self):
    #     """
    #     --->Add Rackspace Backends
    #     """
    #     providers = self.test_config['SUPPORTED_PROVIDERS']
    #     creds = self.credentials['Rackspace']
    #     apikey = creds['username']
    #     apisecret = creds['api_key']
    #
    #     if not apikey or not apisecret:
    #         print "\n>>>Could not find credentials for Rackspace, will not add backend"
    #         return
    #
    #     for prov in providers:
    #         if "Rack" in prov['title']:
    #             title = prov['title']
    #             provider = prov['provider']
    #             print "\n>>>Adding %s backend" % title
    #             backend = backends.add_backend(self.uri, title, provider,
    #                                            apikey, apisecret,
    #                                            cookie=self.cookie,
    #                                            csrf=self.csrf)
    #             self.test_config['BACKENDS'][backend['id']] = backend
    #             #TODO erase the break
    #             break
    #
    #     print"\nList all backends:"
    #     for back in backends.list_backends(self.uri, cookie=self.cookie):
    #         print back['title']
    #
    # def test_022_add_Nephoscale_backend(self):
    #     """
    #     --->Add Nephoscale Backend
    #     """
    #     providers = self.test_config['SUPPORTED_PROVIDERS']
    #     creds = self.credentials['Nephoscale']
    #     apikey = creds['username']
    #     apisecret = creds['password']
    #
    #     if not apikey or not apisecret:
    #         print "\n>>>Could not find credentials for Nephoscale, will not add backend"
    #         return
    #
    #     for prov in providers:
    #         if "Nepho" in prov['title']:
    #             title = prov['title']
    #             provider = prov['provider']
    #             print "\n>>>Addind %s backend" % title
    #             backend = backends.add_backend(self.uri, title, provider,
    #                                            apikey, apisecret,
    #                                            cookie=self.cookie,
    #                                            csrf=self.csrf)
    #             self.test_config['BACKENDS'][backend['id']] = backend
    #
    #     print"\nList all backends:"
    #     for back in backends.list_backends(self.uri, cookie=self.cookie):
    #         print back['title']
    #
    # def test_023_add_DigitalOcean_backend(self):
    #     """
    #     --->Add DigitalOcean Backend
    #     """
    #     providers = self.test_config['SUPPORTED_PROVIDERS']
    #     creds = self.credentials['DigitalOcean']
    #     apikey = creds['client_id']
    #     apisecret = creds['api_key']
    #
    #     if not apikey or not apisecret:
    #         print "\n>>>Could not find credentials for DigitalOcean, will not add backend"
    #         return
    #
    #     for prov in providers:
    #         if "Digital" in prov['title']:
    #             title = prov['title']
    #             provider = prov['provider']
    #             print "\n>>>Addind %s backend" % title
    #             backend = backends.add_backend(self.uri, title, provider,
    #                                            apikey, apisecret,
    #                                            cookie=self.cookie,
    #                                            csrf=self.csrf)
    #             self.test_config['BACKENDS'][backend['id']] = backend
    #
    #     print"\nList all backends:"
    #     for back in backends.list_backends(self.uri, cookie=self.cookie,
    #                                        csrf=self.csrf):
    #         print back['title']
    #
    # def test_024_add_SoftLayer_backend(self):
    #     """
    #     --->Add SoftLayer Backend
    #     """
    #     providers = self.test_config['SUPPORTED_PROVIDERS']
    #     creds = self.credentials['SoftLayer']
    #     apikey = creds['username']
    #     apisecret = creds['api_key']
    #
    #     if not apikey or not apisecret:
    #         print "\n>>>Could not find credentials for SoftLayer, will not add backend"
    #         return
    #
    #     for prov in providers:
    #         if "Soft" in prov['title']:
    #             title = prov['title']
    #             provider = prov['provider']
    #             print "\n>>>Addind %s backend" % title
    #             backend = backends.add_backend(self.uri, title, provider,
    #                                            apikey, apisecret,
    #                                            cookie=self.cookie,
    #                                            csrf=self.csrf)
    #             self.test_config['BACKENDS'][backend['id']] = backend
    #
    #     print"\nList all backends:"
    #     for back in backends.list_backends(self.uri, cookie=self.cookie,
    #                                        csrf=self.csrf):
    #         print back['title']
    #
    #
    # ###########KEYS ACTIONS#####################################
    #
    # def test_030_list_keys(self):
    #     """
    #     -->List Keys
    #     Sends a request to our API to return all our added keys
    #     """
    #     print "\n>>>List of Keys:"
    #     keys = keypairs.list_keys(self.uri, cookie=self.cookie, csrf=self.csrf)\
    #         or {}
    #     if keys == {}:
    #         self.test_config['KEYPAIRS'] = {}
    #     else:
    #         for key in keys:
    #             print key['id']
    #             self.test_config['KEYPAIRS'][key['id']] = key
    #
    # def test_031_add_key(self):
    #     """
    #     --> Add Key
    #     Send a request to our API to add a new Key. The keys name
    #     is the one found in the yaml file in the KEY_NAME:
    #     """
    #     print "\n>>>Asking mist.io to generate private key"
    #     priv_key = keypairs.generate_keypair(self.uri, cookie=self.cookie,
    #                                          csrf=self.csrf)
    #     private = priv_key['priv']
    #     seq = range(300)
    #     name = self.test_config['KEY_NAME'] + str(random.choice(seq))
    #     print "\n>>>Creating Key with name: %s" % name
    #     keypair = keypairs.add_key(self.uri, name, private.strip('\n'),
    #                                cookie=self.cookie, csrf=self.csrf)
    #     self.test_config['KEYPAIRS'][keypair['id']] = keypair
    #
    # def test_032_get_private_key(self):
    #     """
    #     --> Get Private Key
    #     """
    #
    #     for key_id in self.test_config['KEYPAIRS']:
    #         if self.test_config['KEY_NAME'] in key_id:
    #             break
    #     print "\n>>>Asking for private key for Key: %s" % key_id
    #     key = keypairs.get_private_key(self.uri, key_id, cookie=self.cookie,
    #                                    csrf=self.csrf)
    #     print "Got: %s" % key
    #     self.test_config['KEYPAIRS'][key_id]['private'] = key
    #
    # def test_033_get_public_key(self):
    #     """
    #     --> Get Public Key
    #     """
    #
    #     for key_id in self.test_config['KEYPAIRS']:
    #         if self.test_config['KEY_NAME'] in key_id:
    #             break
    #     print "\n>>>Asking for public key for Key: %s" % key_id
    #     key = keypairs.get_public_key(self.uri, key_id, cookie=self.cookie,
    #                                   csrf=self.csrf)
    #     print "Got: %s" % key
    #     self.test_config['KEYPAIRS'][key_id]['public'] = key
    #
    # def test_034_edit_key(self):
    #     """--->Edit Key"""
    #     for key_id in self.test_config['KEYPAIRS']:
    #         if self.test_config['KEY_NAME'] in key_id:
    #             break
    #     #key_id = self.test_config['KEY_NAME']
    #     seq = range(300)
    #     new_name = self.test_config['KEY_NAME'] + str(random.choice(seq))
    #     print"\n>>>Renaming '%s' Key to '%s'" % (key_id, new_name)
    #     keypairs.edit_key(self.uri, key_id, new_name, cookie=self.cookie,
    #                       csrf=self.csrf)
    #     self.test_config['KEYPAIRS'][new_name] = self.test_config['KEYPAIRS'][key_id]
    #     self.test_config['KEYPAIRS'][new_name]['id'] = self.test_config['KEYPAIRS'][key_id]['id']
    #     del self.test_config['KEYPAIRS'][key_id]
    #
    # def test_035_add_second_key(self):
    #     """--->Add second Key"""
    #     print "\n>>>Asking mist.io to generate private key"
    #     priv_key = keypairs.generate_keypair(self.uri, cookie=self.cookie,
    #                                          csrf=self.csrf)
    #     private = priv_key['priv']
    #
    #     #If the randomly generated key name already exists, generate another one
    #     while True:
    #         seq = range(300)
    #         name = self.test_config['KEY_NAME'] + str(random.choice(seq))
    #         if name not in self.test_config['KEYPAIRS']:
    #             break
    #
    #     print "\n>>>Creating Second Key with name: %s" % name
    #     keypair = keypairs.add_key(self.uri, name, private, cookie=self.cookie,
    #                                csrf=self.csrf)
    #     self.test_config['KEYPAIRS'][keypair['id']] = keypair
    #
    # def test_036_delete_key(self):
    #     """Delete Key"""
    #     key_id = self.test_config['KEYPAIRS'].keys()[0]
    #     print "\n>>>Deleting Key %s" % key_id
    #     keypairs.delete_key(self.uri, key_id, cookie=self.cookie,
    #                         csrf=self.csrf)
    #     del self.test_config['KEYPAIRS'][key_id]
    #
    # #########IMAGES LOCATIONS SIZES ACTIONS##################
    # def test_040_list_images(self):
    #     """
    #     --->List Images
    #     Lists all available images for every added Backend
    #     """
    #     for backend_id in self.test_config['BACKENDS']:
    #         #backend_id = self.test_config['BACKENDS'].keys()[0]
    #         print "\n>>>List of images for Backend %s" % \
    #               self.test_config['BACKENDS'][backend_id]['title']
    #         images = backends.list_images(self.uri, backend_id,
    #                                       cookie=self.cookie, csrf=self.csrf)
    #         self.test_config['BACKENDS'][backend_id]['images'] = images
    #         for image in images:
    #             print image['name']
    #
    # def test_041_search_image(self):
    #     """
    #     --->Search for an image
    #     In our API we provide the choice to pass a search _term and
    #     return a list of images with that name. This is the equivalent
    #     with our 'Continue Search on server...' buttom...
    #
    #     Our API is lightyears ahead :-)
    #     """
    #     backend_id = self.test_config['BACKENDS'].keys()[0]
    #     search_term = "Ubuntu"
    #     print "\n>>>Searching for %s image " % search_term
    #
    #     images = backends.list_images(self.uri, backend_id,
    #                                   search_term=search_term,
    #                                   cookie=self.cookie, csrf=self.csrf)
    #     for image in images:
    #         print image['name']
    #
    # def test_041_list_sizes(self):
    #     """
    #     --->List Sizes
    #     Lists all sizes for every added Backend
    #     """
    #     for backend_id in self.test_config['BACKENDS']:
    #         print "\n>>>List of sizes for Backend %s" % \
    #               self.test_config['BACKENDS'][backend_id]['title']
    #
    #         sizes = backends.list_sizes(self.uri, backend_id,
    #                                     cookie=self.cookie, csrf=self.csrf)
    #         self.test_config['BACKENDS'][backend_id]['sizes'] = sizes
    #         for size in sizes:
    #             print size['name']
    #
    # def test_042_list_locations(self):
    #     """
    #     --->List Locations
    #     Lists all locations for every backend
    #     """
    #     for backend_id in self.test_config['BACKENDS']:
    #         print "\n>>>List of locations for Backend %s" % \
    #               self.test_config['BACKENDS'][backend_id]['title']
    #
    #         locations = backends.list_locations(self.uri, backend_id,
    #                                             cookie=self.cookie,
    #                                             csrf=self.csrf)
    #         self.test_config['BACKENDS'][backend_id]['locations'] = locations
    #         for location in locations:
    #             print location['name']
    #
    # ###########MACHINES ACTIONS################################
    # def test_050_list_machines(self):
    #     """
    #     --->List Machines
    #     Lists all our machine for every added Backend
    #
    #     Important: this method will be used in after each machine
    #     action (e.g. reboot, start etc) cause it returns along with
    #     the machines their state. So if we stop a machine, the
    #     'can_start' will become True and 'can_stop' False.
    #
    #     That's why we call this one before each of our machine
    #     actions....
    #     """
    #     for backend_id in self.test_config['BACKENDS']:
    #         print "\n>>>List of machines for Backend %s" % \
    #               self.test_config['BACKENDS'][backend_id]['title']
    #
    #         mach = machines.list_machines(self.uri, backend_id,
    #                                       cookie=self.cookie, csrf=self.csrf)
    #         if mach == {} or mach == []:
    #             self.test_config['BACKENDS'][backend_id]['machines'] = {}
    #         else:
    #             try:
    #                 for machine in mach:
    #                     self.test_config['BACKENDS'][backend_id]['machines'][machine['name']] = machine
    #                     print machine['name'], machine['state']
    #             except KeyError:
    #                 self.test_config['BACKENDS'][backend_id]['machines'] = {}
    #                 for machine in mach:
    #                     self.test_config['BACKENDS'][backend_id]['machines'][machine['name']] = machine
    #                     print machine['name'], machine['state']
    #
    # def test_051_create_machine_on_EC2_NorthEast(self):
    #     """
    #     --->Create Machine
    #     This is the ONE!
    #
    #     Creates a machine!
    #
    #     Params needed are the backend_id, the image_id, the size, the location.
    #     We have some optional params as well:
    #     Script: If we want a script to be run
    #     Key_id: Yes, key_id is optional, our view handles that. So we pass no key_id
    #     to test the ingenuity of our API.
    #
    #     We chose to create a Machine in EC2 NorthEast for many reasons:
    #     We do not want start creatong Machines in every Backend and EC2 is rather
    #     quick in creating machines.
    #
    #     For the machine name:
    #     In order not to create machines with the same name, we take the machine name
    #     provided in the yaml file (MACHINE_NAME) and add a random number next to it.
    #
    #     """
    #     #Find the backend_ip of a EC2 Backend
    #     backend_id = None
    #     image_id = None
    #     size = None
    #     location = None
    #     script = 'touch me'
    #
    #
    #     for b_id in self.test_config['BACKENDS']:
    #         if "EC2 AP SOUTHEAST" in self.test_config['BACKENDS'][b_id]['title']:
    #             backend_id = b_id
    #             break
    #
    #     for key_id in self.test_config['KEYPAIRS']:
    #         if self.test_config['KEY_NAME'] in key_id:
    #             break
    #
    #     #If the randomly generated name already exists, generate another one
    #     while True:
    #         seq = range(300)
    #         name = self.test_config['MACHINE_NAME'] + str(random.choice(seq))
    #         if name not in self.test_config['BACKENDS'][backend_id]['machines']:
    #             break
    #
    #     image_id = self.test_config['BACKENDS'][backend_id]['images'][0]['id']
    #     size = self.test_config['BACKENDS'][backend_id]['sizes'][0]['id']
    #     location = self.test_config['BACKENDS'][backend_id]['locations'][0]['id']
    #
    #
    #     print "\n>>>Will now Create Machine:"
    #     print ">>>>>>>>>>>>>>>>>>>>>>>>>>>>>"
    #     print "Name: %s" % name
    #     print "Backend: %s" % self.test_config['BACKENDS'][backend_id]['title']
    #     print "With Key: %s" % key_id
    #     print "Image Id: %s" % image_id
    #     print "Size Id: %s" % size
    #     print "Location Id: %s" % location
    #     print ">>>>>>>>>>>>>>>>>>>>>>>>>>>>>"
    #
    #     machine = machines.create_machine(self.uri, backend_id, key_id, name,
    #                                       location, image_id, size,
    #                                       cookie=self.cookie, csrf=self.csrf)
    #     print "Created Machine %s" % machine['name']
    #     self.test_050_list_machines()
    #
    # def test_052_reboot_machine(self):
    #     """--->Reboot machine"""
    #     self.test_050_list_machines()
    #     print "\n>>>Reboot Machine:"
    #     for backend_id in self.test_config['BACKENDS']:
    #         for machine in self.test_config['BACKENDS'][backend_id]['machines']:
    #             if self.test_config['MACHINE_NAME'] in machine and \
    #                     self.test_config['BACKENDS'][backend_id]['machines'][machine]['can_reboot']:
    #                 machine_id = self.test_config['BACKENDS'][backend_id]['machines'][machine]['id']
    #                 machines.reboot_machine(self.uri, backend_id, machine_id,
    #                                         cookie=self.cookie, csrf=self.csrf)
    #                 return True
    #
    # def test_053_stop_machine(self):
    #     """--->Stop machine"""
    #     self.test_050_list_machines()
    #     print "\n>>>Stop Machine:"
    #     for backend_id in self.test_config['BACKENDS']:
    #         for machine in self.test_config['BACKENDS'][backend_id]['machines']:
    #             if self.test_config['MACHINE_NAME'] in machine and \
    #                     self.test_config['BACKENDS'][backend_id]['machines'][machine]['can_reboot']:
    #                 machine_id = self.test_config['BACKENDS'][backend_id]['machines'][machine]['id']
    #                 machines.stop_machine(self.uri, backend_id, machine_id,
    #                                       cookie=self.cookie, csrf=self.csrf)
    #                 return True
    #
    # def test_054_start_machine(self):
    #     """--->Start machine"""
    #     self.test_050_list_machines()
    #     print "\n>>>Start Machine:"
    #     for backend_id in self.test_config['BACKENDS']:
    #         for machine in self.test_config['BACKENDS'][backend_id]['machines']:
    #             if self.test_config['MACHINE_NAME'] in machine and \
    #                     self.test_config['BACKENDS'][backend_id]['machines'][machine]['can_start']:
    #                 machine_id = self.test_config['BACKENDS'][backend_id]['machines'][machine]['id']
    #                 machines.start_machine(self.uri, backend_id, machine_id,
    #                                        cookie=self.cookie, csrf=self.csrf)
    #                 return True
    #
    # ###########CLEANING UP#####################################
    #
    # def test_055_destroy_machines(self):
    #     """--->Destroy Machines"""
    #     print "\n>>>Destroy machines:"
    #     for backend_id in self.test_config['BACKENDS']:
    #         for machine in self.test_config['BACKENDS'][backend_id]['machines']:
    #             if self.test_config['MACHINE_NAME'] in machine and self.test_config['BACKENDS'][backend_id]['machines'][machine]['can_destroy']:
    #                 machine_id = self.test_config['BACKENDS'][backend_id]['machines'][machine]['id']
    #                 machines.destroy_machine(self.uri, backend_id, machine_id,
    #                                          cookie=self.cookie, csrf=self.csrf)
    #                 return True
    #
    # def test_935_delete_all_keys(self):
    #     """--->Delete All keys"""
    #     print "\n>>>Deleting all Keys"
    #     for key in keypairs.list_keys(self.uri, cookie=self.cookie,
    #                                   csrf=self.csrf):
    #         if self.test_config['KEY_NAME'] in key['id']:
    #             keypairs.delete_key(self.uri, key['id'], cookie=self.cookie,
    #                                 csrf=self.csrf)
    #             del self.test_config['KEYPAIRS'][key['id']]
    #
    # def test_94_delete_all_backends(self):
    #     """--->Delete All Backends"""
    #     print "\n>>>Deleting all backends:"
    #     for back in backends.list_backends(self.uri, cookie=self.cookie,
    #                                        csrf=self.csrf):
    #         backends.delete_backend(self.uri, back['id'], cookie=self.cookie,
    #                                 csrf=self.csrf)
    #         del self.test_config['BACKENDS'][back['id']]
    #
    # def test_998_remove_user(self):
    #     """--->Remove user"""
    #
    #     print "\n>>>Removing user..."
    #
    #     try:
    #         user_config = {}
    #         execfile(os.getcwd() + '/settings.py', user_config)
    #     except:
    #         raise IOError
    #
    #     conn = MongoClient(config.MONGO_URI)
    #     if not conn:
    #         print "Can't connect to mongodb"
    #     users = conn.mist.users
    #     users.remove({'email': self.username})
    #
    # def test_999_clean_up(self):
    #     """--->Cleaning up"""
    #     print "\n>>>Cleaning up..."
    #     self.test_config['BACKENDS'] = {}
    #     self.test_config['KEYPAIRS'] = {}
    #     self.test_config['SUPPORTED_PROVIDERS'] = []
    #     self.test_config['COOKIE'] = None
    #
    #
    #
    #
    # response_api_token = response.json().get('mist_api_token', None)
    # response_api_token_name = response.json().get('mist_api_token_name', None)
    # print ">>>Trying to logout with a GET:"
    # response = logout(uri, context['cookie'], context['csrf']).post()
    # self.assertEqual(response.status_code, requests.codes.ok,
    #                  msg=response.content)
    # context['csrf'] = response.content.partition('CSRF_TOKEN="')[2].partition('"')[0]
    # csrf_token = response.json()['csrf_token']
    # context['cookie'] = response.headers.get('set-cookie')

def test_mist_openid_store():
    testStore(oidstore.OpenIdMistStore())


test_functions = [
    # test_mist_openid_store
]

test_classes = [
    MistCoreApiSchedulerTests,
    MistCoreApiTokenMigrationTests,
    MistCoreApiTokenTests,

]


def mist_core_tests():
    test_suite = TestSuite()
    mapped_test_functions = map(FunctionTestCase, test_functions)
    test_suite.addTests(mapped_test_functions)
    mapped_test_classes = map(makeSuite, test_classes)
    test_suite.addTests(mapped_test_classes)
    return test_suite

if __name__ == '__main__':
    MockContext = collections.namedtuple('MockContext', ['mist_config'])
    context = MockContext({'EMAIL': EMAIL, 'PASSWORD1': PASSWORD1})
    given_user(context)
    suite = mist_core_tests()
    runner = TextTestRunner(failfast=True)
    result = runner.run(suite)
    given_user(context)
    if result.wasSuccessful():
        sys.exit(0)
    else:
        sys.exit(1)
