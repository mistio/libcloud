from mist.io.tests.gui.features.steps.general import *
from mist.core.helpers import user_from_email
from mist.core.exceptions import UserNotFoundError

from time import time, sleep
from selenium.common.exceptions import NoSuchElementException, WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

try:
    from mist.io.tests.settings import LOCAL
except ImportError:
    LOCAL = True
    pass


@when(u'I visit mist.core')
def visit(context):
    """
    This method will visit the mist.io instance specified by MIST_URL in the
    settings file and if it lands on the sign in page then it will wait for
    the page to load, otherwise if it lands in the splash page then it will
    sleep for one second and then proceed. If you wish to wait for the splash
    page to load then you should use the "Then I wait for the mist.io splash
    page to load" rule.
    """
    context.browser.get(context.mist_config['MIST_URL'])
    try:
        sleep(1)
        context.browser.find_element_by_id("splash")
        sleep(1)
        return
    except NoSuchElementException:
        pass
    wait_for_log_in_page_to_load(context)


def wait_for_log_in_page_to_load(context):
    time_left = time()
    timeout = 120 if LOCAL else 160
    try:
        WebDriverWait(context.browser, timeout).until(
            EC.visibility_of_element_located((By.ID, "top-signup-button")))
    except TimeoutException:
        raise TimeoutException("Signup button did not appear %s "
                               "seconds" % timeout)

    time_left -= time()
    try:
        WebDriverWait(context.browser, time_left).until(
            EC.element_to_be_clickable((By.ID, "top-signup-button")))
    except TimeoutException:
        raise TimeoutException("Signup button did not become clickable after "
                               "%s seconds" % time_left)


@when(u'I click the "{text}" button in the splash page')
def click_splash_button(context, text):
    buttons = context.browser.find_elements_by_class_name("btn")
    for button in buttons:
        if text.lower() in button.text.lower():
            button.click()
            return

    assert False, u'Could not find %s button in the splash page' % text


@then(u'I should see a header with title "{text}"')
def see_header_with_title(context, text):
    titles = context.browser.find_elements_by_class_name("ui-title")
    for title in titles:
        if text in title.text:
            return

    assert False, u'Could not find title with text %s in the page' % text


@then(u'I should see a button that contains "{text}"')
def click_button(context, text):
    buttons = context.browser.find_elements_by_class_name("ui-btn")
    for button in buttons:
        if text in button.text:
            return
    buttons = context.browser.find_elements_by_class_name("button")
    for button in buttons:
        if text in button.text:
            return

    assert False, u'Could not find button that contains %s' % text


@given(u'There is no user in the db with email "{email}"')
def check_if_user_exists(context, email):
    if context.mist_config['DUMMY_USER_DB_CHECK']:
        return
    email = context.mist_config['EMAIL']
    if not email:
        raise ValueError("No such email found in the configuration")
    try:
        user = user_from_email(email)
        user.delete()
        return
    except UserNotFoundError:
        return


@given(u'There is a user in the db with email "{email}"')
def step_impl(context, email):
    if context.mist_config['DUMMY_USER_DB_CHECK']:
        return
    user_from_email(email)
