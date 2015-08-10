from mist.core.tests.gui.features.steps.login import *
from mist.core.helpers import user_from_email
from mist.core.exceptions import UserNotFoundError
from selenium.common.exceptions import NoSuchElementException


@when(u'I visit "{page}" until "{element_id}" loads')
def visit_page_and_wait_for_load(context, page, element_id):
    url = context.mist_configuration.get(page, None)
    if not url:
        raise ValueError("No such page identifier has been configured(%s)",
                         page)
    try:
        context.browser.get(url)
        end_time = time() + 10
        while time() < end_time:
            some_element = context.browser.find_element_by_id(element_id)
            display = some_element.value_of_css_property("display")
            if 'none' in display:
                return
            sleep(2)
        assert False, u'Page took longer than %s seconds to load' % str(10)
    except:
        sleep(5)


@then(u'I input my "{email}" in the field with id "{element_id}"')
def give_input_to_a_field(context, email, element_id):
    email = context.mist_configuration.get(email, None)
    if not email:
        raise ValueError("No such email has been configured(%s)", email)
    field = context.browser.find_element_by_id(element_id)
    if not field:
        raise ValueError("Field with id %s has not been found", element_id)
    field.send_keys(email)


@then(u'I press the button with id "{button_id}"')
def press_button_with_id(context, button_id):
    button = context.browser.find_element_by_id(button_id)
    if not button:
        raise ValueError("Could not find any button with id %s", button_id)
    button.click()


@then(u'I click the Sign In button in the Github form')
def press_button_with_id(context):
    """
    This is a very specific method only for the Github sign in form
    :param context:
    :return:
    """
    button = context.browser.execute_script("return $('#login > form > div.auth-form-body > input.btn')")
    if not button:
        raise ValueError("Could not find Sign In button in github form")
    if type(button) == list and len(button) > 1:
        raise ValueError("Found more than one Sign in buttons in the Github form")
    button[0].click()


@given(u'There is no user in the db with email "{email}"')
def check_if_user_exists(context, email):
    email = context.mist_configuration.get(email, None)
    if not email:
        raise ValueError("No such email found in the configuration")
    try:
        user_from_email(email)
    except UserNotFoundError:
        return
    raise ValueError("There is already a user with that email in the database. "
                     "Aborting!")

@given(u'I am not logged in to mist.io')
def step_impl(context):
    """
    Checks to see if it is currently logged in to mist.io
    and if it is it logs out
    :param context:
    :return:
    """
    try:
        gravatar = context.browser.find_element_by_id("me-btn")
        if gravatar:
            context.execute_steps(u'''
            When I click the Gravatar
            When I click the "Logout" button
            And I wait for 3 seconds''')
    except NoSuchElementException as e:
        pass
