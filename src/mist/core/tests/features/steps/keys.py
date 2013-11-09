"""  File : keys.py

    When:
        I press the Create button                                   |keys_press_create_button()
        I click "{text}" key button                                 |keys_click_key_button_by_text()

    Then:
        I should see the Keys menu                                  |keys_see_keys_menu()
        I should see the "{text}" key button                        |keys_see_key_button()
        I should not see the "{text}" key button                    |keys_not_see_key_button()

    Other:
        Given a key named "{name}"                                  |keys_given_key()
        When I delete all keys                                      |keys_delete_all_keys()

"""
from behave import *
from time import sleep
from general import time_fast, time_mid, time_slow, time_vslow


@when(u'I press the Create button')
def keys_press_create_button(context):
    context.browser.find_by_css('#keys .add-button')[0].click()
    sleep(time_fast)
    return True


@when(u'I click "{text}" key button')
def keys_click_key_button_by_text(context, text):
    keys_count = len(context.browser.find_by_css('#keys-list li'))
    for i in range(keys_count):
        if context.browser.find_by_css('#keys-list li')[i].find_by_css('div.ui-btn-text .name').text == text:
            context.browser.find_by_css('#keys-list li')[i].find_by_css('div.ui-btn-text .name').click()
            return
    assert False, u'Unable to find "%s" key button' % text


@then(u'I should see the Keys menu')
def keys_see_keys_menu(context):
    assert len(context.browser.find_by_css('#keys')) == 1, u'Keys menu is not visible'


@then(u'I should see the "{text}" key button')
def keys_see_key_button(context, text):
    keys_count = len(context.browser.find_by_css('#keys-list li'))
    for i in range(keys_count):
        if context.browser.find_by_css('#keys-list li')[i].find_by_css('div.ui-btn-text .name').text == text:
            return
    assert False, u'Unable to find %s key button' % text


@then(u'I should not see the "{text}" key button')
def keys_not_see_key_button(context, text):
    keys_count = len(context.browser.find_by_css('#keys-list li'))
    for i in range(keys_count):
        if context.browser.find_by_css('#keys-list li')[i].find_by_css('div.ui-btn-text .name').text == text:
            assert False, u'Key button %s exists' % text


@given(u'a key named "{name}"')
def keys_given_key(context, name):
    context.execute_steps(u"""
        When I visit mist.io
        When I click the Keys menu button
        When I press the Create button
        Then "Create key" popup should be active
        When I type "%s" in "Name:" field
        When I click the "Generate" button
        When I wait for 2 seconds
        When I click the "Create" button
        When I wait until "Create key" popup is hidden
        Then I should see the "%s" key button
        When I click the "Home" button
        Then I should see "mist.io"
    """ % (name, name))


@when(u'I delete all keys')
def keys_delete_all_keys(context):
    context.execute_steps(u"""
        When I visit mist.io
        When I click the Keys menu button
        Then I should see the Keys menu
    """)
    keys_buttons_count = len(context.browser.find_by_css('#keys-list li'))
    for i in range(keys_buttons_count+1):
        context.browser.find_by_css('#keys-list li')[0].find_by_css('a').click()
        sleep(time_fast)
        context.execute_steps(u"""
            When I click the "Delete" button
            When I click the "Yes" button
            Then I should see the Keys menu
        """)
        sleep(time_fast)
