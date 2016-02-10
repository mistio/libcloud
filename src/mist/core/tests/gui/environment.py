import sys
import json
import random
import logging

log = logging.getLogger(__name__)

from mist.io.tests.helpers.selenium_utils import choose_driver

from selenium.webdriver.remote.errorhandler import NoSuchWindowException


def before_all(context):
    """
    Load the configuration settings and setup the context
    """
    log.info("Starting before all hook")
    import mist.io.tests.settings as settings
    context.mist_config = dict()
    context.mist_config['browser'] = choose_driver()
    context.browser = context.mist_config['browser']
    context.mist_config['NAME'] = settings.NAME
    context.mist_config['EMAIL'] = settings.EMAIL
    context.mist_config['PASSWORD1'] = settings.PASSWORD1
    context.mist_config['PASSWORD2'] = settings.PASSWORD2
    context.mist_config['LOCAL'] = settings.LOCAL
    context.mist_config['DEBUG'] = settings.DEBUG
    context.mist_config['NON_STOP'] = '--stop' not in sys.argv
    context.mist_config['ERROR_NUM'] = 0
    context.mist_config['MIST_URL'] = settings.MIST_URL
    context.mist_config['MP_DB_DIR'] = settings.MP_DB_DIR
    context.mist_config['MAIL_PATH'] = settings.MAIL_PATH
    context.mist_config['SCREENSHOT_PATH'] = settings.SCREENSHOT_PATH
    context.mist_config['JS_CONSOLE_LOG'] = settings.JS_CONSOLE_LOG
    context.mist_config['BROWSER_FLAVOR'] = settings.BROWSER_FLAVOR
    context.mist_config['CREDENTIALS'] = settings.CREDENTIALS
    context.mist_config['MACHINE_NAME'] = "TESTMACHINE" + str(random.randint(1, 10000))
    context.mist_config['KEY_NAME'] = "TESTKEY" + str(random.randint(1, 10000))
    context.mist_config['GOOGLE_TEST_EMAIL'] = settings.GOOGLE_TEST_EMAIL
    context.mist_config['GOOGLE_TEST_PASSWORD'] = settings.GOOGLE_TEST_PASSWORD
    context.mist_config['GITHUB_TEST_EMAIL'] = settings.GITHUB_TEST_EMAIL
    context.mist_config['GITHUB_TEST_PASSWORD'] = settings.GITHUB_TEST_PASSWORD
    context.mist_config['GOOGLE_REGISTRATION_TEST_EMAIL'] = settings.GOOGLE_REGISTRATION_TEST_EMAIL
    context.mist_config['GOOGLE_REGISTRATION_TEST_PASSWORD'] = settings.GOOGLE_REGISTRATION_TEST_PASSWORD
    context.mist_config['GITHUB_REGISTRATION_TEST_EMAIL'] = settings.GITHUB_REGISTRATION_TEST_EMAIL
    context.mist_config['GITHUB_REGISTRATION_TEST_PASSWORD'] = settings.GITHUB_REGISTRATION_TEST_PASSWORD
    log.info("Finished with the bulk of the test settings")
    if settings.LOCAL:
        log.info("Initializing behaving mail")
        from behaving.mail import environment as behaving_mail
        # with this behaving will get the path to save and retrieve mails
        context.mail_path = settings.MAIL_PATH
        # calling behaving to setup it's context variables.
        behaving_mail.before_all(context)
    log.info("Finished with before_all hook. Starting tests")


def after_scenario(context, scenario):
    if scenario.status == 'failed':
        if context.mist_config['NON_STOP']:
            num = context.mist_config['ERROR_NUM'] = context.mist_config['ERROR_NUM'] + 1
            try:
                context.browser.get_screenshot_as_file(context.mist_config['SCREENSHOT_PATH'] + '.{0}.png'.format(str(num)))
            except NoSuchWindowException:
                pass
        else:
            try:
                context.browser.get_screenshot_as_file(context.mist_config['SCREENSHOT_PATH'] + '.png')
            except NoSuchWindowException:
                pass


def after_all(context):
    if context.mist_config['BROWSER_FLAVOR'] == 'chrome':
        js_console_logs = context.mist_config['browser'].get_log('browser')
        formatted_js_console_logs = json.dumps(js_console_logs, indent=5)
        fp = open(context.mist_config['JS_CONSOLE_LOG'], 'w')
        fp.write(formatted_js_console_logs)
        fp.close()
    context.mist_config['browser'].quit()
    if context.mist_config.get('browser2'):
        context.mist_config['browser2'].quit()
