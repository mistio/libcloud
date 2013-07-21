import string

from behave import *
from time import sleep
from random import randrange, choice


def rand_str(length=8, chars=string.letters + string.digits):
    return ''.join([choice(chars) for i in range(length)])
    
    
@when(u'I click "{button_text}" button in "{parent_id}"')
def click_button_by_text_and_parent(context, button_text, parent_id):
    buttons_count = context.browser.evaluate_script("$('#%s span.ui-btn-text').size()" % parent_id)
    for i in range(0, buttons_count):
        if context.browser.find_by_css('#%s span.ui-btn-text' % parent_id)[i].value == button_text:
            context.browser.find_by_css('#%s span.ui-btn-text' % parent_id)[i].click()
            sleep(1)
            return
    assert False, u'Unable to find %s button inside %s' % (button_text, parent_id)


@then(u'"{panel_id}" panel should be {state}')
def check_panel_state(context, panel_id, state):
    if not context.browser.find_by_css('#%s' % panel_id)[0].has_class('ui-panel-%s' % state):
        assert False, u'Panel %s is not %s' % (panel_id, state)


@then(u'"{popup_id}" popup should be {state}')
def backend_popup_state(context, popup_id, state):
    if not context.browser.find_by_css('#%s' % popup_id)[0].has_class('ui-popup-%s' % state):
        assert False, u'Popup %s is not %s' %(popup_id, state)
