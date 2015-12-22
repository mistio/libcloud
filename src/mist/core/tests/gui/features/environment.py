import os
import json
import random
from pymongo import MongoClient

from behaving.mail import environment as behaving_mail
from selenium.common.exceptions import NoSuchElementException

from mist.core import config
from mist.core.helpers import user_from_email

from mist.io.tests.helpers.selenium_utils import choose_driver

try:
    from mist.io.tests.settings import CREDENTIALS, LOCAL, DEBUG, BASE_DIR, TEST_DIR, \
        MIST_URL, NAME, EMAIL, PASSWORD1, PASSWORD2, MAIL_PATH, DUMMY_USER_DB_CHECK, \
        GOOGLE_TEST_EMAIL, GOOGLE_TEST_PASSWORD, \
        GITHUB_TEST_EMAIL, GITHUB_TEST_PASSWORD, \
        BROWSER_FLAVOR, SINGLE_RUN
except ImportError:
    pass


def before_all(context):
    """
    Load the configuration settings and setup the context
    """
    if LOCAL:
        try:
            user = user_from_email(EMAIL)
            user.delete()
        except:
            pass

    context.mist_config = dict()
    context.mist_config['browser'] = choose_driver()
    context.mist_config['BASE_DIR'] = BASE_DIR
    context.mist_config['TEST_DIR'] = TEST_DIR
    context.mist_config['MP_DB_DIR'] = os.path.join(BASE_DIR, 'mp_db.json')
    context.mist_config['MAIL_PATH'] = os.path.join(BASE_DIR, MAIL_PATH)
    if SINGLE_RUN:
        context.mist_config['JS_CONSOLE_LOGS'] = os.path.join(BASE_DIR, 'var/log/js_console.log')
    else:
        context.mist_config['JS_CONSOLE_LOGS'] = os.path.join(BASE_DIR, 'var/log/js_console_' + EMAIL + '.log')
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

    # if not LOCAL:
    #     docker_info = docker_all_in_one(flavor="io")
    #     context.remote_info = docker_info

    context.mist_config['MIST_URL'] = MIST_URL
    # if LOCAL else docker_info['URL']

    # this is for behaving to get the correct mail path
    context.mail_path = os.getcwd() + MAIL_PATH

    # calling behaving to setup it's context variables.
    behaving_mail.before_all(context)

    context.browser = context.mist_config['browser']


def after_step(context, step):
    if step.status == 'failed':
        if DEBUG:
            import pdb
            pdb.set_trace()
        else:
            if SINGLE_RUN:
                context.mist_config['browser'].get_screenshot_as_file(
                    BASE_DIR + "/test.png")
            else:
                context.mist_config['browser'].get_screenshot_as_file(
                    BASE_DIR + "/test_" + EMAIL + ".png")
    try:
        async_popup_header = context.mist_config['browser'].find_element_by_css_selector("#dialog-popup h1.ui-title.ui-caps")
        if "deployment" in async_popup_header.text.lower():
            ok_button = context.mist_config['browser'].find_element_by_css_selector("#dialog-popup a.ui-btn-d.ui-caps")
            ok_button.click()

    except NoSuchElementException:
        pass


def after_all(context):
    if BROWSER_FLAVOR == 'chrome':
        js_console_logs = context.mist_config['browser'].get_log('browser')
        formatted_js_console_logs = json.dumps(js_console_logs, indent=5)
        fp = open(context.mist_config['JS_CONSOLE_LOGS'], 'w')
        fp.write(formatted_js_console_logs)
        fp.close()
    context.mist_config['browser'].quit()
    if context.mist_config.get('browser2'):
        context.mist_config['browser2'].quit()
    # if not LOCAL:
    #     node = context.remote_info['node']
    #     container = context.remote_info['container']
    #     node.kill(container)
    #     node.remove_container(container)


def get_mongo_connection():
    return MongoClient(config.MONGO_URI)
