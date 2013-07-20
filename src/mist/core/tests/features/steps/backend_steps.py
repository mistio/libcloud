import email
import string
from time import sleep
from random import randrange
from random import choice
from behave import *


# Valid backend properties for testing purposes
BACKEND_PROVIDER = 'ec2_ap_northeast'
BACKEND_APIKEY = 'AKIAJERGAZQO7YBXK4JA'
BACKEND_APISECRET = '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'



# General backend functions



@then(u'backend no.{index} should be {state}')
def backend_click_backend(context, index, state):
    if not context.browser.find_by_css('#backend-buttons .backend-button')[int(index)].has_class(state):
        assert False


def rand_str(length=8, chars=string.letters + string.digits):
    return ''.join([choice(chars) for i in range(length)])
    

@when(u'I click "{button_text}" button in "{parent_id}"')
def click_button_by_text_and_parent(context, button_text, parent_id):
    buttons_count = context.browser.evaluate_script("$('#%s span.ui-btn-text').size()" % parent_id)
    for i in range(0, buttons_count):
        if context.browser.find_by_css('#%s span.ui-btn-text' % parent_id)[i].value == button_text:
            context.browser.find_by_css('#%s span.ui-btn-text' % parent_id)[i].click()
            break
    assert 'Button %s not found' % button_text
    

@then(u'the "{panel_id}" panel should be {state}')
def backend_panel_state(context, panel_id, state):
    if not context.browser.find_by_css('#%s' % panel_id)[0].has_class('ui-panel-%s' % state):
        assert False


@then(u'I should see {count} backend buttons')
def backend_see_backend_buttons(context, count):
    if not context.browser.evaluate_script("$('#backend-buttons span.ui-btn-text').size()") == int(count):
        assert False
        
        
@when(u'I create {count} {mode} backends')
def backend_create_backend(context, count, mode):
    for i in range(0, int(count)):
        context.execute_steps(u"""
            When I click "Add backend" button in "add-backend-button"
             And I wait for 1 seconds
                Then the "add-backend" panel should be open
            When I click on the Select backend button
             And I wait for 1 seconds
                Then I should see a list of providers
            %s
             And I fill in "create-backend-key" with "%s"
             And I fill in "create-backend-secret" with "%s"
             And I click "Add" button in "add-backend"
             And I wait for 1 seconds
                Then the "add-backend" panel should be closed
                 And I should see %d backend buttons
        """%('When I click a random provider from the list' if mode == 'dummy' else 'When I click an Amazon provider',
             rand_str() if mode == 'dummy' else BACKEND_APIKEY,
             'apisecret' if mode == 'dummy' else BACKEND_APISECRET,
             i + 1))
        if mode == 'valid':
            break



# Add backend functions



@when(u'I click on the Select backend button')
def backend_click_select_provider(context):
    context.browser.find_by_css('.select-backend-collapsible').click()


@then(u'I should see a list of providers')
def backend_see_list_of_providers(context):
    if not context.browser.find_by_css('.select-backend-collapsible')[0].has_class('ui-collapsible-collapsed'):
        if context.browser.evaluate_script("$('#add-backend .select-listmenu li').size()") > 0:
            return True # TODO: Count the number of supported providers and compare it to list size
    assert False


@when(u'I click a random provider from the list')
def backend_click_random_provider(context):
    providers_count = context.browser.evaluate_script("$('#add-backend .select-listmenu li').size()")
    script = "$('#add-backend .select-listmenu a').eq(%d).click()" % randrange(0, providers_count - 1)
    context.browser.execute_script(script)
    sleep(1)
  
  
@when(u'I click an Amazon provider')
def backend_click_amazon_provider(context):
    context.browser.execute_script("$('#add-backend .select-listmenu a').eq(0).click()")
    sleep(1)  



# Edit backend functions


@when(u'I click on the backend button no.{index}')
def backend_click_backend(context, index):
    context.browser.find_by_css('#backend-buttons span.ui-btn-text')[int(index)].click()
    sleep(1)    


@then(u'"{popup_id}" popup should be {state}')
def backend_popup_state(context, popup_id, state):
    if not context.browser.find_by_css('#%s' % popup_id)[0].has_class('ui-popup-%s' % state):
        assert False


@then(u'backend should be {state}')
def backend_backend_is_enabled(context, state):
    if not context.browser.evaluate_script("$('#edit-backend .ui-slider-handle').attr('aria-valuetext')") == state:
        assert False


@when(u'I click on the state switch')
def backend_click_state_switch(context):
    context.browser.find_by_css('#edit-backend .ui-slider a')[0].click()



