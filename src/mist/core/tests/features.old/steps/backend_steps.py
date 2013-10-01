# File : backend_steps.py
#
#   When:
#       I type a {key_type} apikey                                  |backend_type_apikey()
#       I type a {secret_type} apisecret                            |backend_type_apisecret()
#       I click the backend button no.{index}                       |backend_click_backend_by_index()
#       I flip the backend switch                                   |backend_flip_switch()
#
#   Then:
#       I should see {count} backend buttons                        |backend_see_backend_buttons()
#       backend switch should be {state}                            |backend_check_switch_state()
#       backend no.{index} should be {state}                        |backend_check_backend_state_by_index()
#
#   Other:
#       When I add one {mode} backend                               |backend_easy_add_backend()
#       When I select a random backend from the list                |backend_select_random_backend()
#
#   Info:
#       key/secret types : Amazon, Rackspace, random
#          switch states : Enabled, Disabled
#         backend states : online, offline
#      add backend modes : Amazon, Rackspace, dummy
#

from behave import *
from time import sleep
from general_steps import time_fast, rand_str

# Valid backend properties for testing purposes
EC2_BACKEND_PROVIDER = 'ec2_ap_northeast'
EC2_BACKEND_APIKEY = 'AKIAJERGAZQO7YBXK4JA'
EC2_BACKEND_APISECRET = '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'

RACKSPACE_BACKEND_PROVIDER = 'rackspace_dfw'
RACKSPACE_BACKEND_APIKEY = 'unwebme'
RACKSPACE_BACKEND_APISECRET = '853e73d90b5da2a19b75fbd084e043b4'


@when(u'I type a {key_type} apikey')
def backend_type_apikey(context, key_type):
    if key_type == 'Rackspace':
        key = RACKSPACE_BACKEND_APIKEY
    elif key_type == 'Amazon':
        key = EC2_BACKEND_APIKEY
    elif key_type == 'random':
        key = rand_str()
    else:
        assert False, u'"%s" is not a valid key type' % key_type
        
    context.browser.execute_script("$('#create-backend-key').val('%s').trigger('change')" % key)
    sleep(time_fast)	
    return True


@when(u'I type a {secret_type} apisecret')
def backend_type_apisecret(context, secret_type):
    if secret_type == 'Rackspace':
        secret = RACKSPACE_BACKEND_APISECRET
    elif secret_type == 'Amazon':
        secret = EC2_BACKEND_APISECRET
    elif secret_type == 'random':
        secret = rand_str()
    else:
        assert False, u'"%s" is not a valid secret type' % secret_type
        
    context.browser.execute_script("$('#create-backend-secret').val('%s').trigger('change')" % secret)
    sleep(time_fast)                                                  
    return True


@when(u'I click the backend button no.{index}')
def backend_click_backend_by_index(context, index):
    backend_buttons_count = context.browser.evaluate_script("$('#backend-buttons .backend-button').size()")
    if backend_buttons_count >= int(index):
        context.browser.execute_script("$('#backend-buttons .ui-btn-text').eq(%d).click()" % int(index))
        sleep(time_fast)
        return True
    assert False, u'Index is out of range %d > %d' % (int(index), backend_buttons_count - 1)


@when(u'I flip the backend switch')
def backend_flip_switch(context):
    if context.browser.evaluate_script("$('#edit-backend .ui-slider-handle').attr('aria-valuetext')") == 'Enabled':
        new_val = 'Disabled'
    else:
        new_val = 'Enabled'
    context.browser.execute_script("$('#edit-backend .backend-toggle').eq(0).val('%s').slider('refresh').trigger('change')" % new_val)
    sleep(time_fast)
    return True


@then(u'I should see {count} backend buttons')
def backend_see_backend_buttons(context, count):
    backend_buttons_count = context.browser.evaluate_script("$('#backend-buttons .backend-button').size()")
    if backend_buttons_count == int(count):
        return True
    elif backend_buttons_count < int(count):
        assert False, u'There are less than %s backend buttons' % count
    assert False, u'There are more than %s backend buttons' % count


@then(u'backend switch should be {state}')
def backend_check_switch_state(context, state):
    if context.browser.evaluate_script("$('#edit-backend .ui-slider-handle').attr('aria-valuetext')") == state:
        return True
    assert False, u'Backend switch is not "%s"' % state


@then(u'backend no.{index} should be {state}')
def backend_check_backend_state_by_index(context, index, state):
    if context.browser.evaluate_script("$('#backend-buttons .backend-button').eq(%d).hasClass('%s')" % (int(index), state)):
        return True
    assert False, u'Backend no.%s is not %s' % (index, state)


@when(u'I add one {mode} backend')
def backend_easy_add_backend(context, mode):
    existing_backends_count = context.browser.evaluate_script("$('#backend-buttons .backend-button').size()")
    context.execute_steps(u"""
        When I click the "Add backend" button
        Then "Add backend" panel should be open
        When I click the "Select backend" collapsible
        Then I should see a list from "Select backend" collapsible""")
    if mode == 'Rackspace':
        context.execute_steps(u"""
        When I click item no.9 from "Select backend" collapsible list
        And I type a Rackspace apikey
        And I type a Rackspace apisecret""")
    elif mode == 'EC2':
        context.execute_steps(u"""
        When I click the "Add backend" button
        Then "Add backend" panel should be open
        When I click the "Select provider" collapsible
        And I click item no.0 from "Select provider" collapsible list
        And I use my EC2_CREDENTIALS
        And I click the "Add" Button
        Then I should see "EC2 AP NORTHEAST""")
    elif mode == 'dummy':
        context.execute_steps(u"""
        When I select a random backend from the list
        And I type a random apikey
        And I type a random apisecret""")
    else:
        assert False, u'"%s" is not a valid backend mode' % mode
    context.execute_steps(u"""
        When I click the "Add" button
        Then "Add backend" panel should be closed
        And I should see %d backend buttons""" % (existing_backends_count + 1))


@when(u'I select a random backend from the list')
def backend_select_random_backend(context):
    backends_count = context.browser.evaluate_script("$('#add-backend .select-listmenu li').size()")
    context.browser.execute_script("$('#add-backend .select-listmenu a').eq(%d).click()" % randrange(0, backends_count - 1))
    sleep(time_fast)
    return True
