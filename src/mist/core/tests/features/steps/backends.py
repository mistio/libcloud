"""  File : backends.py

    Given:
        credentials                                                 |backends_credentials()

    When:
        I use my {credentials}                                      |backends_use_credentials()
        I click the backend button no.{index}                       |backends_click_backend_by_index()
        I flip the backend switch                                   |backends_flip_switch()

    Then:
        backend switch should be {state}                            |backends_check_switch_state() 
        backend no.{index} should be {state}                        |backends_check_backend_state_by_index()
        I should see {count} backend buttons                        |backends_see_backend_buttons()

    Other:
        Given a {mode} backend                                      |backends_easy_add_backend()
        When I delete all backends                                  |backends_delete_all()

    Info:
        credentials type : EC2_CREDENTIALS, RACKSPACE_CREDENTIALS
        backend switch state : Enabled, Disabled
        backend state : online, offline
        add backend modes : Amazon, Rackspace, dummy

"""
import string
from behave import *
from time import sleep
from random import randrange, choice
from general_steps import time_fast, rand_str

EC2_KEY=""
EC2_SECRET=""
RACK_USER=""
RACK_KEY=""

@given(u'credentials')
def backends_credentials(context):
    import os
    
    global EC2_KEY,EC2_SECRET,RACK_USER,RACK_KEY
    
    user_config = {}
    file = os.getcwd() + "/settings.py"
    execfile (file, user_config)
    creds = user_config['BACKEND_KEYS']
    EC2_KEY = creds['EC2']['api_key']
    EC2_SECRET = creds['EC2']['api_secret']
    RACK_USER = creds['Rackspace']['username']
    RACK_KEY = creds['Rackspace']['api_key']
    
@when(u'I use my {credentials}')
def backends_use_credentials(context, credentials):
    if credentials == "EC2_CREDENTIALS":
        context.browser.execute_script("$('input#create-backend-key').eq(0).val('%s').trigger('change')" % EC2_KEY)
        context.browser.execute_script("$('input#create-backend-secret').eq(0).val('%s').trigger('change')" % EC2_SECRET)
        sleep(time_fast)
        return True
    elif credentials =="RACKSPACE_CREDENTIALS":
        context.browser.execute_script("$('input#create-backend-key').eq(0).val('%s').trigger('change')" % RACK_USER)
        context.browser.execute_script("$('input#create-backend-secret').eq(0).val('%s').trigger('change')" % RACK_KEY)
        sleep(time_fast)
        return True
    assert False, u'"%s" credentials not supported'

@when(u'I click the backend button no.{index}')
def backends_click_backend_by_index(context, index):
    backend_buttons_count = context.browser.evaluate_script("$('#backend-buttons .backend-button').length")
    if backend_buttons_count > int(index):
        context.browser.execute_script("$('#backend-buttons .ui-btn-text').eq(%d).click()" % int(index))
        sleep(time_fast)
        return True
    assert False, u'Index is out of range'

@when(u'I flip the backend switch')
def backends_flip_switch(context):
    state = context.browser.evaluate_script("$('.backend-toggle').val()")
    context.browser.execute_script("$('.backend-toggle').val('%s' == '1' ? '0' : '1').slider('refresh').trigger('change')" % state)
    sleep(time_fast)
    return True

@then(u'backend switch should be {state}')
def backends_check_switch_state(context, state):
    if context.browser.evaluate_script("$('#edit-backend .ui-slider-handle').attr('aria-valuetext')") == state:
        return True
    assert False, u'Backend switch is not "%s"' % state

@then(u'backend no.{index} should be {state}')
def backends_check_backend_state_by_index(context, index, state):
    if context.browser.evaluate_script("$('#backend-buttons .backend-button').eq(%d).hasClass('%s')" % (int(index), state)):
        return True
    assert False, u'Backend no.%s is not %s' % (index, state)

@then(u'I should see {count} backend buttons')
def backends_see_backend_buttons(context, count):
    backend_buttons_count = context.browser.evaluate_script("$('#backend-buttons .backend-button').size()")
    if backend_buttons_count == int(count):
        return True
    elif backend_buttons_count < int(count):
        assert False, u'There are less than %s backend buttons' % count
    assert False, u'There are more than %s backend buttons' % count

@given(u'a {mode} backend')
def backends_easy_add_backend(context, mode):
    existing_backends_count = context.browser.evaluate_script("$('#backend-buttons .backend-button').size()")
    context.execute_steps(u"""
        When I click the "Add backend" button
        Then "Add backend" panel should be open
        When I click the "Select provider" collapsible""")
    if mode == 'Rackspace':
        context.execute_steps(u"""
        When I click item no.9 from "Select backend" collapsible list
        And I type a Rackspace apikey
        And I type a Rackspace apisecret""")
    elif mode == 'EC2':
        context.execute_steps(u"""
        When I click item no.0 from "Select provider" collapsible list
        And I use my EC2_CREDENTIALS
        And I click the "Add" Button
        Then I should see "EC2 AP NORTHEAST" """)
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

@when(u'I delete all backends')
def backends_delete_all(context):
    backend_buttons_count = context.browser.evaluate_script("$('#backend-buttons .backend-button').length")
    for i in range(backend_buttons_count):
        context.execute_steps(u"""
            When I click the backend button no.%d
            Then "Edit backend" popup should be active
            When I click the "Delete" button
            And I click the "Yes" button
            And I wait until "Edit backend" popup is hidden
            Then I should see %d backend buttons
        """ % (0, backend_buttons_count - i-1))
        sleep(time_fast)
