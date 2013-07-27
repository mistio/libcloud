# File : key_steps.py
#
#   When:
#       I click Keys menu button                                      |key_click_keys_menu_button()
#       I click the Generate button                                   |key_click_generate_button()
#       I check Key no.{index}                                        |key_check_key_by_index()
#       I click Yes button to delete key                              |key_confirm_key_deletion()
#       
#   Then:
#       I should see Keys menu                                        |key_see_keys_menu() 
#       I should see {count} key buttons                              |key_see_key_buttons()
#       key button no.{index} should have the default tag             |key_key_has_default_tag()
#

from behave import *
from time import sleep
from general_steps import time_fast, time_slow, time_vslow


@when(u'I click Keys menu button')
def key_click_keys_menu_button(context):
    context.browser.execute_script("$('#home-menu li a').eq(2).click()")
    sleep(time_slow)
    return True


@when(u'I click the Generate button')
def key_click_generate_button(context):
    context.browser.execute_script("$('#dialog-add-key .ui-btn-hidden').eq(0).click()")
    sleep(time_vslow)
    return True


@when(u'I check Key no.{index}')
def key_check_key_by_index(context, index):
    context.browser.execute_script("$('#keys-list li').eq(%d).find('label .ui-btn-text').eq(0).click()" % int(index))
    sleep(time_fast)
    return True


@when(u'I click Yes button to delete key')
def key_confirm_key_deletion(context):
    context.browser.execute_script("$('#dialog-confirm .ui-btn').eq(1).find('button').click()")
    sleep(time_fast)
    return True


@then(u'I should see Keys menu')
def key_see_keys_menu(context):
    if context.browser.evaluate_script("$('#keys').size()") == 1:
        return True
    assert False, u'Keys menu is not visible'


@then(u'I should see {count} key buttons')
def key_see_key_buttons(context, count):
    key_buttons_count = context.browser.evaluate_script("$('#keys-list li').size()")
    if key_buttons_count == int(count):
        return True
    assert False, u'There are %s key buttons instead of %s' % (key_buttons_count, count)


@then(u'key button no.{index} should have the default tag')
def key_key_has_default_tag(context, index):
    if context.browser.evaluate_script("$('#keys-list li').eq(%d).find('.tag').size()" % int(index)) == 1:
        return True
    assert False, u'Key button no.%s does not have the default tag' % index
