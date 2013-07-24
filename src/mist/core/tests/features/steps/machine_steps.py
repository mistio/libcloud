# File : machine_steps.py
#
#   When:
#       I click Machines menu button                                  |machine_click_machines_menu_button()
#       user with keys, Select Key collapsible should be enabeld      |machine_select_key_collapsible_enabled()
#       user with keys, click Select Key and select key no.{index}    |machine_select_key()
#       user with no keys, Generate Key collapsible should be enabled |machine_generate_key_collapsible_enabled()
#       user with no keys, click Generate Key                         |machine_generate_key()
#
#   Then:
#       "the {header}" panel should be {state}                        |check_panel_state() 
#       "the {header}" popup should be {state}                        |check_popup_state()
#       "the {text}" collapsible should {state} collapsed             |check_collapsible_collapsed_state()
#       I should see a list from "{text}" collapsible                 |see_list_from_collapsible()
#       
#   Other:
#       Return a random string                                        |rand_str()
#
#   Info:
#       panel states: open, closed
#       popup states: active, hidden
#       collapsibled states: be, not be
#

from behave import *
from time import sleep
from general_steps import time_fast


@when(u'I click Machines menu button')
def machine_click_machines_menu_button(context):
    context.browser.execute_script("$('#home-menu li a').eq(0).click()")
    sleep(time_fast)
    return True


@when(u'user with keys, Select Key collapsible should be enabeld')
def machine_select_key_collapsible_enabled(context):
    if 'Select Key' in context.browser.evaluate_script("$('.select-key-collapsible').eq(0).find('span.ui-btn-text').text()"):
        if context.browser.evaluate_script("$('select-key-collapsible').eq(0).hasClass('ui-disabled')"):
            assert False, u'"Select Key" collapsible is Disabled'
    else:
        print u'\tUser does not have any keys'
    return True


@when(u'user with keys, click Select Key and select key no.{index}')
def machine_select_key_by_index(context, index):
    if 'Select Key' in context.browser.evaluate_script("$('.select-key-collapsible').eq(0).find('span.ui-btn-text').text()"):
        context.execute_steps(u"""
            When I click 'Select Key' collapsible
            Then I should see a list from 'Select Key' collapsible
            When I select list item no.%d from 'Select Key' collapsible """ % int(index))
    else:
        print u'\tUser does not have any keys'
    return True    


@when(u'user with no keys, click Generate Key')
def machine_generate_key(context):
    if 'Generate Key' in context.browser.evaluate_script("$('.generate-key-collapsible').eq(0).find('span.ui-btn-text').text()"):
        context.browser.execute_script("$('.generate-key-collapsible').eq(0).find('span.ui-btn-text').click()")
        sleep(time_fast)
    else:
        print u'\tUser do not have any keys'
    return


@when(u'user with no keys, Generate Key collapsible should be enabled')
def machine_generate_key_collapsible_enabled(context):
    if 'Generate Key' not in context.browser.evaluate_script("$('.generate-key-collapsible').eq(0).find('span.ui-btn-text').text()"):
        print u'\tUser does not have any keys'
        return
    if not context.browser.find_by_css('.generate-key-collapsible')[0].has_class('.ui-disabled'):
        return
    assert False, u'Collapsible is disabled'
    
    
@then(u'I should see Machines menu')
def machine_see_machine_menu(context):
    if context.browser.evaluate_script("$('#machines').size()") != 1:
        assert False, u'Machines menu is not visible'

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
    
    
@when(u'I click "{text}" machine button')
def machine_see_machine_button(context, text):
    machines_count = context.browser.evaluate_script("$('#machines #machines-list li').size()")
    for i in range(0, machines_count):
        if context.browser.evaluate_script("$('#machines #machines-list li').eq(%d).find('div.ui-btn-text .name').text()" % i) == text:
            context.browser.execute_script("$('#machines #machines-list li').eq(%d).find('div.ui-btn-text .name').click()" % i)
            sleep(1)
            return
    assert False, u'Unable to find machine button'
    

@then(u'I should see "{text}" machine menu')
def machine_see_machine_button(context, text):
    if not context.browser.find_by_css('#single-machine-name').value == text:
        assert False, u'Unable to find machine button'
    
