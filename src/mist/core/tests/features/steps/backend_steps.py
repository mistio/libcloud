from behave import *
from time import sleep
from help_steps import *


# Valid backend properties for testing purposes
BACKEND_PROVIDER = 'ec2_ap_northeast'
BACKEND_APIKEY = 'AKIAJERGAZQO7YBXK4JA'
BACKEND_APISECRET = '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'


@then(u'backend no.{index} should be {state}')
def backend_backend_button_state(context, index, state):
    if not context.browser.find_by_css('#backend-buttons .backend-button')[int(index)].has_class(state):
        assert False, u'Backend no.%s is not %s' % (index, state)


@then(u'I should see {count} backend buttons')
def backend_see_backend_buttons(context, count):
    if not context.browser.evaluate_script("$('#backend-buttons .backend-button').size()") == int(count):
        assert False, u'There are not exactly %s backends' % count


@when(u'I create {count} {mode} backends')
def backend_create_backend(context, count, mode):
    # There is capability of creating only one valid backend :/
    existing_backends_count = context.browser.evaluate_script("$('#backend-buttons .backend-button').size()")
    for i in range(0, int(count)):
        context.execute_steps(u"""
            When I click "Add backend" button in "add-backend-button"
            Then "add-backend" panel should be open
            When I click on the Select backend button
            Then I should see a list of providers
            %s
            And I fill in "create-backend-key" with "%s"
            And I fill in "create-backend-secret" with "%s"
            And I click "Add" button in "add-backend"
            Then "add-backend" panel should be closed
            And I should see %d backend buttons
            
        """  %('When I click a random provider from the list' if mode == 'dummy' else 'When I click an Amazon provider',
               rand_str() if mode == 'dummy' else BACKEND_APIKEY,
              'apisecret' if mode == 'dummy' else BACKEND_APISECRET,
               existing_backends_count + i + 1))
               
        if mode == 'valid':
            break


@when(u'I click on the Select backend button')
def backend_click_select_provider(context):
    context.browser.find_by_css('.select-backend-collapsible').click()
    sleep(1)


@then(u'I should see a list of providers')
def backend_see_list_of_providers(context):
    # TODO: Count the number of supported providers and compare it to list
    if not context.browser.find_by_css('.select-backend-collapsible')[0].has_class('ui-collapsible-collapsed'):
        if context.browser.evaluate_script("$('#add-backend .select-listmenu li').size()") < 1:
            assert False, u'There is no list of providers'
    else:
        assert False, u'List did not collapse'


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


@when(u'I click on the backend button no.{index}')
def backend_click_backend(context, index):
    context.browser.find_by_css('#backend-buttons span.ui-btn-text')[int(index)].click()
    sleep(1)    


@then(u'backend should be {state}')
def backend_backend_state(context, state):
    if not context.browser.evaluate_script("$('#edit-backend .ui-slider-handle').attr('aria-valuetext')") == state:
        assert False, u'Backend is not %s' % state


@when(u'I click on the state switch')
def backend_click_state_switch(context):
    context.browser.find_by_css('#edit-backend .ui-slider a')[0].click()
    sleep(1)
