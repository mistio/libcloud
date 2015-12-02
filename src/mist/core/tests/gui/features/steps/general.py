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
    This method will visit the mist.core instance specified by MIST_URL in the
    settings file and if it lands on the sign in page then it will wait for
    the page to load, otherwise if it lands in the splash page then it will
    sleep for one second and then proceed. If you wish to wait for the splash
    page to load then you should use the "Then I wait for the mist.io splash
    page to load" rule.
    """
    if not i_am_in_homepage(context):
        context.browser.get(context.mist_config['MIST_URL'])

    timeout = time() + 4
    while time() < timeout:
        try:
            context.browser.find_element_by_id("top-signup-button")
            wait_for_log_in_page_to_load(context)
            return
        except NoSuchElementException:
            try:
                context.browser.find_element_by_id("splash")
                wait_for_splash_to_load(context)
                return
            except NoSuchElementException:
                pass
        sleep(1)
    assert False, "Do not know if I am at the landing page or the home page"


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


@then(u'I should see a header with title "{text}"')
def see_header_with_title(context, text):
    titles = context.browser.find_elements_by_class_name("ui-title")
    for title in titles:
        title_text = safe_get_element_text(title)
        if text in title_text:
            return

    assert False, u'Could not find title with text %s in the page' % text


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


@then(u'I refresh the page for specific providers')
def refresh_page(context):
    my_provider = context.browser.find_element_by_css_selector("#machine-list div.ui-block-c span.tag:first-child")
    # my_provider_text = safe_get_element_text(my_provider)
    if my_provider.text == "SoftLayer":
        context.browser.refresh()
    elif my_provider.text == "NephoScale":
        context.browser.refresh()
    else:
        return


@when(u'I rename my script with "{name}" name')
def rename_script(context, name):
    script_name_holder = context.browser.find_element_by_id("script-edit")
    script_name_field = script_name_holder.find_element_by_id("script-edit-new-name")
    script_name_field.clear()
    script_name_field.send_keys(name)


@when(u'I fill a specific script with "{text}" in the script textfield')
def fill_script(context, text):
    script_textarea_holder = context.browser.find_element_by_id("add-script")
    script_textarea = script_textarea_holder.find_element_by_id("url-script-script")
    script_textarea.clear()
    script_textarea.send_keys('#!/bin/bash'+u'\ue007'+text)