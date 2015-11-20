import random
import os
from pymongo import MongoClient
from hashlib import sha256

from behaving.mail import environment as behaving_mail
from behaving.web.steps import *
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.common.by import By

from mist.core import config
from mist.core.helpers import user_from_email

try:
    from mist.io.tests.settings import CREDENTIALS, LOCAL, DEBUG, BASE_DIR, TEST_DIR, \
        MIST_URL, NAME, EMAIL, PASSWORD1, PASSWORD2, MAIL_PATH, DUMMY_USER_DB_CHECK, \
        GOOGLE_TEST_EMAIL, GOOGLE_TEST_PASSWORD, \
        GITHUB_TEST_EMAIL, GITHUB_TEST_PASSWORD
except ImportError:
    pass

from mist.io.tests.helpers.docker_utils import docker_all_in_one
from mist.io.tests.helpers.selenium_utils import choose_driver


def before_all(context):
    """
    Load the configuration settings and setup the context
    """
    try:
        user = user_from_email(EMAIL)
        user.delete()
    except:
        pass
    try:
        with MongoClient(config.MONGO_URI) as conn:
            username = EMAIL
            password = sha256(PASSWORD1).hexdigest()
            users = conn.mist.users
            users.remove({'email': EMAIL})
            user = {'email': username,
                    'password': password,
                    'status': 'confirmed',
                    'role': 'Admin'
                    }
            users.save(user, safe=True)
    except:
        pass

    context.browser = choose_driver()

    context.mist_config = dict()
    context.mist_config['BASE_DIR'] = BASE_DIR
    context.mist_config['TEST_DIR'] = TEST_DIR
    context.mist_config['MP_DB_DIR'] = os.path.join(BASE_DIR, 'mp_db.json')
    context.mist_config['MAIL_PATH'] = os.getcwd() + MAIL_PATH
    context.mist_config['CREDENTIALS'] = CREDENTIALS
    context.mist_config['MACHINE_NAME'] = "TESTMACHINE" + str(random.randint(1, 10000))
    context.mist_config['KEY_NAME'] = "TESTKEY" + str(random.randint(1, 10000))
    context.mist_config['NAME'] = NAME
    context.mist_config['EMAIL'] = EMAIL
    context.mist_config['PASSWORD1'] = PASSWORD1
    context.mist_config['PASSWORD2'] = PASSWORD2
    context.mist_config['DUMMY_USER_DB_CHECK'] = DUMMY_USER_DB_CHECK
    context.mist_config['GOOGLE_TEST_EMAIL'] = GOOGLE_TEST_EMAIL
    context.mist_config['GOOGLE_TEST_PASSWORD'] = GOOGLE_TEST_PASSWORD
    context.mist_config['GITHUB_TEST_EMAIL'] = GITHUB_TEST_EMAIL
    context.mist_config['GITHUB_TEST_PASSWORD'] = GITHUB_TEST_PASSWORD

    if not LOCAL:
        docker_info = docker_all_in_one(flavor="io")
        context.remote_info = docker_info

    context.mist_config['MIST_URL'] = MIST_URL if LOCAL else docker_info['URL']

    # this is for behaving to get the correct mail path
    context.mail_path = os.getcwd() + MAIL_PATH

    # calling behaving to setup it's context variables.
    behaving_mail.before_all(context)


def after_step(context, step):
    #import ipdb
    #ipdb.set_trace()
    if step.status == 'failed':
        if DEBUG:
            import pdb
            pdb.set_trace()
        else:
            context.browser.get_screenshot_as_file(BASE_DIR + "/test.png")

    try:
        async_popup_header = context.browser.find_element_by_css_selector("#dialog-popup h1.ui-title.ui-caps")
        if "deployment" in async_popup_header.text.lower():
            ok_button = context.browser.find_element_by_css_selector("#dialog-popup a.ui-btn-d.ui-caps")
            ok_button.click()

    except NoSuchElementException:
        pass



def after_all(context):
    context.browser.quit()
    if not LOCAL:
        node = context.remote_info['node']
        container = context.remote_info['container']
        node.kill(container)
        node.remove_container(container)


def get_mongo_connection():
    return MongoClient(config.MONGO_URI)
