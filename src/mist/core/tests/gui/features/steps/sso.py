from behave import *
from time import time, sleep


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
