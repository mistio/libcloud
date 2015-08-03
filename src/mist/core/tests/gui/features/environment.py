import random
import os
from pymongo import MongoClient
from hashlib import sha256

from behaving import environment as benv
from behaving.web.steps import *

from mist.core import config
from mist.core.helpers import user_from_email

try:
    from mist.io.tests.settings import CREDENTIALS, LOCAL, DEBUG, BASE_DIR, GOOGLE_TEST_EMAIL, GOOGLE_TEST_EMAIL_PASSWORD, GITHUB_TEST_EMAIL, GITHUB_TEST_EMAIL_PASSWORD
except ImportError:
    pass

from mist.io.tests.helpers.docker_utils import docker_all_in_one
from mist.io.tests.helpers.selenium_utils import choose_driver


def before_all(context):

    context.name = "Mist Tester"
    context.email = "tester@mist.io"
    context.password1 = "!2#4mist"
    context.password2 = "!2#4mister"
    try:
        user = user_from_email(context.email)
        user.delete()
    except:
        pass
    try:
        with MongoClient(config.MONGO_URI) as conn:
            username = context.email
            password = sha256(context.password1).hexdigest()
            users = conn.mist.users
            users.remove({'email' : username})
            user = {'email': username,
                    'password': password,
                    'status': 'confirmed',
                    'role': 'Admin'}
            users.save(user, safe=True)
    except:
        pass


    context.mail_path = os.getcwd() + '/var/mail/'
    benv.before_all(context)
    context.browser = choose_driver()
    if LOCAL:
        context.mist_url = "https://staging.ops.mist.io"
    else:
        docker_info = docker_all_in_one(flavor="io")
        context.remote_info = docker_info
        context.mist_url = docker_info['URL']

    context.credentials = CREDENTIALS
    context.machine_name = "TESTMACHINE" + str(random.randint(1, 10000))
    context.key_name = "TESTKEY" + str(random.randint(1, 10000))
    context.mist_configuration = dict()
    context.mist_configuration['GOOGLE_TEST_EMAIL'] = GOOGLE_TEST_EMAIL
    context.mist_configuration['GOOGLE_TEST_EMAIL_PASSWORD'] = GOOGLE_TEST_EMAIL_PASSWORD
    context.mist_configuration['GITHUB_TEST_EMAIL'] = GITHUB_TEST_EMAIL
    context.mist_configuration['GITHUB_TEST_EMAIL_PASSWORD'] = GITHUB_TEST_EMAIL_PASSWORD


def after_step(context, step):
    if step.status == 'failed':
        if DEBUG:
            import pdb
            pdb.set_trace()
        else:
            context.browser.get_screenshot_as_file(BASE_DIR + "/test.png")


def after_all(context):
    context.browser.quit()
    if not LOCAL:
        node = context.remote_info['node']
        container = context.remote_info['container']
        node.kill(container)
        node.remove_container(container)


def get_mongo_connection():
    return MongoClient(config.MONGO_URI)
