"""  File : keys.py

    When:
        I press the Create button                                   |keys_press_create_button()
        I click "{text}" key button                                 |keys_click_key_button_by_text()

    Then:
        I should see the Keys menu                                  |keys_see_keys_menu()
        I should see the "{text}" key button                        |keys_see_key_button()
        I should not see the "{text}" key button                    |keys_not_see_key_button()

    Other:
        Given a key named "{name}"                                  |keys_given_a_key()
        When I delete all keys                                      |keys_delete_all_keys()

"""
from behave import *
from time import sleep
from general_steps import time_fast, time_mid, time_slow, time_vslow


@when(u'I press the Create button')
def keys_press_create_button(context):
    context.browser.execute_script("$('#keys .add-button').eq(0).click()")
    sleep(time_fast)
    return True

@when(u'I click "{text}" key button')
def keys_click_key_button_by_text(context, text):
    keys_count = context.browser.evaluate_script("$('#keys-list li').size()")
    for i in range(keys_count):
        if context.browser.evaluate_script("$('#keys-list li').eq(%d).find('div.ui-btn-text .name').text()" % i) == text:
            context.browser.execute_script("$('#keys-list li').eq(%d).find('div.ui-btn-text .name').click()" % i)
            sleep(time_fast)
            return
    assert False, u'Unable to find "%s" key button' % text

@then(u'I should see the Keys menu')
def keys_see_keys_menu(context):
    if context.browser.evaluate_script("$('#keys').length") == 1:
        return True
    assert False, u'Keys menu is not visible'

@then(u'I should see the "{text}" key button')
def keys_see_key_button(context, text):
    keys_count = context.browser.evaluate_script("$('#keys-list li').length")
    for i in range(keys_count):
        if context.browser.evaluate_script("$('#keys-list li').eq(%d).find('div.ui-btn-text .name').text()" % i) == text:
            return  True
    assert False, u'Unable to find %s key button' % text

@then(u'I should not see the "{text}" key button')
def keys_not_see_key_button(context, text):
    keys_count = context.browser.evaluate_script("$('#keys-list li').length")
    for i in range(keys_count):
        if context.browser.evaluate_script("$('#keys-list li').eq(%d).find('div.ui-btn-text .name').text()" % i) == text:
            assert False, u'Key button %s exists' % text
    return True

@given(u'a key named "{name}"')
def keys_given_a_key(context, name):
    context.execute_steps(u"""
        When I click the Keys menu button
        Then I should see the Keys menu
        When I press the Create button
        When I type "%s" in "Name:" field
        When I click the "Generate" button
        When I wait for 2 seconds
        When I click the "Create" button
        Then I should see the "%s" key button
        When I click the "Home" button
    """ % (name, name))

@when(u'I delete all keys')
def keys_delete_all_keys(context):
    context.execute_steps(u"""
        When I click the Keys menu button
        Then I should see the Keys menu
    """)
    keys_buttons_count = context.browser.evaluate_script("$('#keys-list li').length")
    for i in range(keys_buttons_count):
        context.browser.execute_script("$('#keys-list li').eq(0).find('a').click()")
        sleep(time_fast)
        context.execute_steps(u"""
            Then I should see "Public Key"
            When I click the "Delete" button
            And I click the "Yes" button
            Then I should see "Keys"
        """)
        sleep(time_fast)
