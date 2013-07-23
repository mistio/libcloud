from behave import *
from time import sleep
from help_steps import *


@when(u'I click Machines button')
def machine_click_machine_menu_button(context):
    context.browser.find_by_css('#home-menu li')[0].click()
    sleep(1)
    

@then(u'I should see Machines menu')
def machine_see_machine_menu(context):
    if context.browser.evaluate_script("$('#machines').size()") != 1:
        assert False, u'Machines menu is not visible'
    
    
@when(u'user with keys, Select Key collapsible should be enabeld')
def machine_select_key_collapsible_enabled(context):
    if 'Select Key' not in context.browser.evaluate_script("$('.select-key-collapsible').eq(0).find('span.ui-btn-text').text()"):
        print u'\tUser does not have any keys'
        return
    if not context.browser.find_by_css('.select-key-collapsible')[0].has_class('.ui-disabled'):
        return
    assert False, u'Collapsible is disabled'

    
@when(u'user with keys, click Select Key and select a key')
def machine_select_key(context):
    if 'Select Key' not in context.browser.evaluate_script("$('.select-key-collapsible').eq(0).find('span.ui-btn-text').text()"):
        print u'\tUser does not have any keys'
        return
        
    context.execute_steps(u"""
        When I click 'Select Key' collapsible
        Then I should see a list from 'Select Key' collapsible
        When I select list item no.0 from 'Select Key' collapsible
    
    """)
    
    
@when(u'user with no keys, click Generate Key')
def machine_generate_key(context):
    if 'Generate Key' not in context.browser.evaluate_script("$('.generate-key-collapsible').eq(0).find('span.ui-btn-text').text()"):
        print u'\tUser do not have keys'
        return
    
    context.browser.execute_script("$('.generate-key-collapsible').eq(0).find('span.ui-btn-text').click()")
    sleep(1)


@when(u'user with no keys, Generate Key collapsible should be enabled')
def machine_select_key_collapsible_enabled(context):
    if 'Generate Key' not in context.browser.evaluate_script("$('.generate-key-collapsible').eq(0).find('span.ui-btn-text').text()"):
        print u'\tUser does not have any keys'
        return
    if not context.browser.find_by_css('.generate-key-collapsible')[0].has_class('.ui-disabled'):
        return
    assert False, u'Collapsible is disabled'
    
    
    

@then(u'launch button should be enabled')
def machine_launch_button_is_enabled(context):
    if context.browser.evaluate_script("$('#create-machine-ok').parent().hasClass('ui-disabled')"):
        assert False, u'Launch button is disabled'
    

@when(u'I launch machine')
def machine_launch_machine(context):
    context.browser.execute_script("$('#create-machine-ok').click()")
    sleep(2)
    
        
@then(u'I should see a "{text}" machine button')
def machine_see_machine_button(context, text):
    machines_count = context.browser.evaluate_script("$('#machines #machines-list li').size()")
    for i in range(0, machines_count):
        if context.browser.evaluate_script("$('#machines #machines-list li').eq(%d).find('div.ui-btn-text .name').text()" % i) == text:
            return        
    assert False, u'Unable to find machine button'
    
    
@when(u'I click a "{text}" machine button')
def machine_see_machine_button(context, text):
    machines_count = context.browser.evaluate_script("$('#machines #machines-list li').size()")
    for i in range(0, machines_count):
        if context.browser.evaluate_script("$('#machines #machines-list li').eq(%d).find('div.ui-btn-text .name').text()" % i) == text:
            context.browser.execute_script("$('#machines #machines-list li').eq(%d).find('div.ui-btn-text .name').click()" % i)
    assert False, u'Unable to find machine button'
    
