# File : backend_steps.py
#
#   When:
#       I type {key_type} apikey in "{field_id}"                    |backend_type_apikey_in_field()
#       I type {secret_type} apisecret in "{field_id}"              |backend_type_apisecret_in_field()
#       I click the backend button no.{index}                       |backend_click_backend_by_index()
#       I click the backend switch                                  |backend_click_switch()
#       I click Yes to remove backend                               |backend_click_yes_to_remove_backend()
#       I click a random backend from the list                      |backend_click_random_backend()
#
#   Then:
#       I should see {count} backend buttons                        |backend_see_backend_buttons() 
#       backend switch should be {state}                            |backend_check_switch_state()
#       backend no.{index} should be {state}                        |backend_check_backend_state_by_index()
#       
#   Other:
#       When I add one {mode} backend                               |backend_easy_add_backend() # Attention: For debugging ONLY!
#        
#   Info:
#       key/secret types: Amazon, Rackspace, random
#       switch states: Enabled, Disabled
#       backend states: online, offline
#       easy add backend modes: Amazon, Rackspace, dummy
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


@when(u'I type {key_type} apikey in "{field_id}"')
def backend_type_apikey_in_field(context, key_type, field_id):
    if key_type == 'Rackspace':
        key = RACKSPACE_BACKEND_APIKEY
    elif key_type == 'Amazon':
        key = EC2_BACKEND_APIKEY
    elif key_type == 'random':
        key = rand_str()
    else:
        assert False, u'"%s" is not a valid key type' % key_type
    if context.browser.evaluate_script("$('#%s').size()" % field_id) > 0:
        context.browser.find_by_css('#%s' % field_id).fill(key) # Would normaly use jQuery, but it won't trigger proper events
        sleep(time_fast)                                        # to enable 'Add' button
        return True
    assert False, 'Unable to find "%s" field' % field_id


@when(u'I type {secret_type} apisecret in "{field_id}"')
def backend_type_apisecret_in_field(context, secret_type, field_id):
    if secret_type == 'Rackspace':
        secret = RACKSPACE_BACKEND_APISECRET
    elif secret_type == 'Amazon':
        secret = EC2_BACKEND_APISECRET
    elif secret_type == 'random':
        secret = rand_str()
    else:
        assert False, u'"%s" is not a valid key type' % secret_type
    if context.browser.evaluate_script("$('#%s').size()" % field_id) > 0:
        context.browser.find_by_css('#%s' % field_id).fill(secret) # Would normaly use jQuery, but it won't trigger proper events
        sleep(time_fast)                                           # to enable 'Add' button
        return True
    assert False, 'Unable to find "%s" field' % field_id


@when(u'I click the backend button no.{index}')
def backend_click_backend_by_index(context, index):
    backend_buttons_count = context.browser.evaluate_script("$('#backend-buttons .backend-button').size()")
    if backend_buttons_count >= int(index):
        context.browser.execute_script("$('#backend-buttons .ui-btn-text').eq(%d).click()" % int(index))
        sleep(time_fast)
        return True
    assert False, u'Index is out of range %d > %d' % (int(index), backend_buttons_count - 1)


@when(u'I click the backend switch')
def backend_click_switch(context):
    #context.browser.execute_script("$('#edit-backend .ui-slider a').eq(0).click()") # Why u no work??
    context.browser.find_by_css('#edit-backend .ui-slider a')[0].click()
    sleep(time_fast)
    return True


@when(u'I click Yes to remove backend')
def backend_click_yes_to_remove_backend(context):
    context.browser.execute_script("$('#backend-delete-confirm .ui-btn-hidden').eq(0).click()")
    sleep(time_fast)
    return True


@when(u'I click a random backend from the list')
def backend_click_random_backend(context):
    providers_count = context.browser.evaluate_script("$('#add-backend .select-listmenu li').size()")
    script = "$('#add-backend .select-listmenu a').eq(%d).click()" % randrange(0, providers_count - 1)
    context.browser.execute_script(script)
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


#Use this function ONLY for debugging
@when(u'I add one {mode} backend')
def backend_easy_add_backend(context, mode):
    existing_backends_count = context.browser.evaluate_script("$('#backend-buttons .backend-button').size()")
    context.execute_steps(u"""
        When I click the "Add backend" button in "add-backend-button"
        Then the "Add backend" panel should be open
        When I click the "Select backend" collapsible
        Then I should see a list from "Select backend" collapsible """)
    if mode == 'Rackspace':
        context.execute_steps(u"""
            When I click item no.9 from the "Select backend" collapsible list
            And I type Rackspace apikey in "create-backend-key"
            And I type Rackspace apisecret in "create-backend-secret" """)
    elif mode == 'Amazon':
        context.execute_steps(u"""
            When I click item no.0 from the "Select backend" collapsible list
            And I type Amazon apikey in "create-backend-key"
            And I type Amazon apisecret in "create-backend-secret" """)
    elif mode == 'dummy':
        context.execute_steps(u"""
            When I click a random backend from the list
            And I type random apikey in "create-backend-key"
            And I type random apisecret in "create-backend-secret" """)
    else:
        assert False, u'"%s" is not a valid backend mode' % secret_type
    context.execute_steps(u"""
        When I press "create-backend-ok"
        And I wait for 1 seconds
        Then the "Add backend" panel should be closed
        And I should see %d backend buttons""" % (existing_backends_count + 1))
