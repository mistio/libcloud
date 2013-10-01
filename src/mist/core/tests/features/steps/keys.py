from behave import *
from time import sleep
from general_steps import time_fast, time_slow, time_vslow

@when(u'I click Keys menu button')
def key_click_keys_menu_button(context):
    context.browser.execute_script("$('#home-menu li a').eq(2).click()")
    sleep(time_fast)
    return True

@then(u'I should see Keys menu')
def key_see_keys_menu(context):
    if context.browser.evaluate_script("$('#keys').size()") == 1:
        return True
    assert False, u'Keys menu is not visible'
    
@when(u'I fill in Key Name')
def key_name(context):
    context.browser.find_by_css('input#create-key-name')[0].fill("Random Testing Key")

@when(u'I fill in Key Name "{name}"')
def key_name(context, name):
    context.browser.find_by_css('input#create-key-name')[0].fill(name)
    
@then(u'I should see {count} key buttons')
def key_see_key_buttons(context, count):
    sleep(2)
    key_buttons_count = context.browser.evaluate_script("$('#keys-list li').size()")
    if key_buttons_count == int(count):
        return True
    assert False, u'There are %s key buttons instead of %s' % (key_buttons_count, count)
    
@when(u'I create the key')
def create_key(context):
    context.browser.execute_script('$("#create-key-ok").click()')


@given(u'A key named "{name}"')
def given_a_key(context, name):
    context.execute_steps(u"""
        When I click Keys menu button
        Then I should see Keys menu
        When I click the "Create" button
        When I fill in Key Name "%s"
        When I click the "Generate" button
        And I wait for 2 seconds
        Then I should see "Create"
        When I create the key
        Then I should see 1 key buttons
        When I click the "Home" button""" %name)


@when(u'I click "{text}" key button')
def key_click_key_button_by_text(context, text):
    keys_count = context.browser.evaluate_script("$('#keys-list li').size()")
    for i in range(0, keys_count):
        if context.browser.evaluate_script("$('#keys-list li').eq(%d).find('div.ui-btn-text .name').text()" % i) == text:
            context.browser.execute_script("$('#keys-list li').eq(%d).find('div.ui-btn-text .name').click()" % i)
            sleep(1)
            return
    assert False, u'Unable to find machine button'
 
    
@then(u'I should see the "{text}" key button')
def key_see_key_button(context, text):
    keys_count = context.browser.evaluate_script("$('#keys-list li').size()")
    for i in range(0, keys_count):
        if context.browser.evaluate_script("$('#keys-list li').eq(%d).find('div.ui-btn-text .name').text()" % i) == text:
            return        
    assert False, u'Unable to find %s key button' % text    
    
    
@then(u'I should not see the "{text}" key button')
def key_see_key_button(context, text):
    keys_count = context.browser.evaluate_script("$('#keys-list li').size()")
    for i in range(0, keys_count):
        if context.browser.evaluate_script("$('#keys-list li').eq(%d).find('div.ui-btn-text .name').text()" % i) != text:
            return       
    assert False, u'Unable to find %s key button' % text     
