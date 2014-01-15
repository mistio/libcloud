"""  File : backends.py

    Given:
        credentials                                                   |backends_credentials()

    When:
        I use my {provider} credentials                               |backends_use_credentials()
        I flip the backend switch                                     |backends_flip_switch()

    Then:
        I should see {count} backend buttons                          |backends_see_backend_buttons()
        I should see {count} backend buttons within {timeout} seconds |backends_see_backend_buttons_within_timeout()
        backend switch should be {state}                              |backends_check_switch_state()
        backend no.{index} should be {state}                          |backends_check_backend_state_by_index()

    Other:
        Given a {provider} backend                                    |backends_given_backend()
        When I delete all backends                                    |backends_delete_all()
        When I click the backend button no.{index}                    |backends_click_backend_by_index()

    Info:
        providers : EC2, RACKSPACE
        switch states : Enabled, Disabled
        backend states : online, offline

"""
import string
from behave import *
from time import sleep, time
from random import randrange, choice
from general import time_fast, time_slow, rand_str

from mist.core import config

EC2_KEY = ""
EC2_SECRET = ""
RACK_USER = ""
RACK_KEY = ""

@given(u'credentials')
def backends_credentials(context):
    import os

    global EC2_KEY, EC2_SECRET, RACK_USER, RACK_KEY
    global BARE_HOSTNAME, BARE_USER, BARE_KEY, BARE_PRIVATE
    EC2_KEY = config.BACKEND_KEYS['EC2']['api_key']
    EC2_SECRET = config.BACKEND_KEYS['EC2']['api_secret']
    RACK_USER = config.BACKEND_KEYS['Rackspace']['username']
    RACK_KEY = config.BACKEND_KEYS['Rackspace']['api_key']
    BARE_HOSTNAME = config.BACKEND_KEYS['BareMetal']['Hostname']
    BARE_USER = config.BACKEND_KEYS['BareMetal']['User']
    BARE_KEY = config.BACKEND_KEYS['BareMetal']['Key']['name']
    BARE_PRIVATE = config.BACKEND_KEYS['BareMetal']['Key']['private']


@when(u'I use my {provider} credentials')
def backends_use_credentials(context, provider):
    if provider == "EC2":
        context.browser.find_by_css('input#create-backend-key').fill(EC2_KEY)
        context.browser.find_by_css('input#create-backend-secret').fill(EC2_SECRET)
        return
    elif provider =="RACKSPACE":
        context.browser.find_by_css('input#create-backend-key').fill(EC2_USER)
        context.browser.find_by_css('input#create-backend-secret').fill(EC2_KEY)
        return
    elif provider =="BAREMETAL":
        context.browser.find_by_css('input#create-bareserver-ip').fill(BARE_HOSTNAME)
        context.browser.find_by_css('input#ROOTcreate-bareserver-user').fill(BARE_USER)
        context.execute_steps(u"""
        When I click the "Select Key" collapsible
        Then I should see a list from "Select Key" collapsible
        When I click "%s" from "Select Key" collapsible list
        And I wait for 2 seconds
        """ % BARE_KEY)
        return
    assert False, u'"%s" credentials not supported'


@when(u'I flip the backend switch')
def backends_flip_switch(context):
    # TODO: Flip switch without using excecute_script
    state = context.browser.find_by_css('.backend-toggle').value
    context.browser.execute_script("$('.backend-toggle').val('%s' == '1' ? '0' : '1').slider('refresh').trigger('change')" % state)
    sleep(time_fast)


@then(u'I should see {count} backend buttons')
def backends_see_backend_buttons(context, count):
    backend_buttons_count = len(context.browser.find_by_css('#backend-buttons .backend-button'))
    if backend_buttons_count == int(count):
        return
    elif backend_buttons_count < int(count):
        assert False, u'There are less than %s backend buttons' % count
    assert False, u'There are more than %s backend buttons' % count


@then(u'I should see {count} backend buttons within {timeout} seconds')
def backends_see_backend_buttons_within_timeout(context, count, timeout):
    begin = end = time()
    while end - begin <= int(timeout):
        backend_buttons_count = len(context.browser.find_by_css('#backend-buttons .backend-button'))
        if backend_buttons_count == int(count):
            return
        end = time()
        sleep(time_slow)
    if backend_buttons_count < int(count):
        assert False, u'There are less than %s backend buttons' % count
    assert False, u'There are more than %s backend buttons' % count


@then(u'backend switch should be {state}')
def backends_check_switch_state(context, state):
    current_state = 'Enabled' if int(context.browser.find_by_css('.backend-toggle').value) else 'Disabled'
    assert current_state == state, u'Backend switch is not "%s"' % state


@then(u'backend no.{index} should be {state}')
def backends_check_backend_state_by_index(context, index, state):
    if context.browser.find_by_css('#backend-buttons .backend-button')[int(index)].has_class('%s' % state):
        return True
    assert False, u'Backend no.%s is not %s' % (index, state)


@given(u'a {provider} backend')
def backends_given_backend(context, provider):
    existing_backends_count = len(context.browser.find_by_css('#backend-buttons .backend-button'))
    context.execute_steps(u"""
            When I click the "Home" button
            When I click the "Add backend" button
            Then "Add backend" panel should be open
            When I click the "Select provider" collapsible
            Then I should see a list from "Select provider" collapsible
        """)
    if provider == 'Rackspace':
        context.execute_steps(u"""
            When I click item no.9 from "Select backend" collapsible list
            When I use my RACKSPACE credentials
        """)
    elif provider == 'EC2':
        context.execute_steps(u"""
            When I click "EC2 AP NORTHEAST" from "Select provider" collapsible list
            When I use my EC2 credentials
        """)
    else:
        assert False, u'"%s" is not a valid backend provider' % provider
    context.execute_steps(u"""
            When I click the "Add" Button
            #Then I should see %d backend buttons within 10 seconds
        """
        % (existing_backends_count + 1))


@when(u'I delete all backends')
def backends_delete_all(context):
    backend_buttons_count = len(context.browser.find_by_css('#backend-buttons .backend-button'))
    for i in range(backend_buttons_count):
        context.execute_steps(u"""
            When I visit mist.io
            When I click the backend button no.0
            Then "Edit backend" popup should be active
            When I click the "Delete" button
            When I click the "Yes" button
            When I wait until "Edit backend" popup is hidden
            Then I should see %d backend buttons
        """ % (backend_buttons_count - i-1))
        sleep(time_fast)


@when(u'I click the backend button no.{index}')
def backends_click_backend_by_index(context, index):
    backend_buttons_count = len(context.browser.find_by_css('#backend-buttons .backend-button'))
    if backend_buttons_count > int(index):
        context.browser.find_by_css('#backend-buttons .ui-btn-text')[int(index)].click()
        sleep(time_fast)
        return
    assert False, u'Index is out of range'

@when(u'I change the name of the backend to "{new_name}"')
def rename_backend(context, new_name):
    try:
        context.browser.find_by_css('#edit-backend input.ui-input-text').fill(new_name)
    except:
        assert False, u'Could not fill in new name'

@when(u'I add my ssh Key')
def add_ssh_key(context):
    context.execute_steps(u"""
    When I click the Keys menu button
    Then I should see the Keys menu
    When I press the Create button
    Then "Create key" popup should be active
    When I type "%s" in "Name:" field
    And I type "%s" in "Private Key:" field
    And I click the "Create" button
    And I wait until "Create key" popup is hidden
    Then I should see the "%s" key button
    And I visit mist.io
    """ % (BARE_KEY, BARE_PRIVATE, BARE_KEY) )