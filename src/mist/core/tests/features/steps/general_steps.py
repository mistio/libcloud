# File : general_steps.py
#
#   When:
#       I click the "{text}" button in "{parent_id}"                |click_button_by_text_and_parent()
#       I click the "{text}" collapsible                            |click_collapsible_by_text()
#       I click item no.{index} from the "{text}" collapsible list  |click_item_from_collapsible_list()
#
#   Then:
#       the "{header}" panel should be {state}                      |check_panel_state() 
#       the "{header}" popup should be {state}                      |check_popup_state()
#       the "{text}" collapsible should be {state}                  |check_collapsible_state()
#       I should see a list from "{text}" collapsible               |see_list_from_collapsible()
#       "{element_id}" should be filled                             |element_is_filled()
#       
#   Other:
#       Return a random string                                      |rand_str()
#
#   Info:
#       panel states: open, closed
#       popup states: active, hidden
#       collapsible states: enabled, disabled
#       
#       element_is_filled() refers to elements like textareas for now...
#

import string
from behave import *
from time import sleep
from random import randrange, choice

time_fast = 1
time_mid  = 3
time_slow = 5
time_vslow = 7


@when(u'I click the "{text}" button in "{parent_id}"')
def click_button_by_text_and_parent(context, text, parent_id):
    buttons_count = context.browser.evaluate_script("$('#%s .ui-btn-text').size()" % parent_id)
    for i in range(0, buttons_count):
        if context.browser.evaluate_script("$('#%s .ui-btn-text').eq(%d).text()" % (parent_id, i)) == text:
            context.browser.execute_script("$('#%s .ui-btn-text').eq(%d).click()" % (parent_id, i)) 
            sleep(time_fast)
            return True
    assert False, u'Unable to find "%s" button in "%s"' % (text, parent_id)


@when(u'I click the "{text}" collapsible')
def click_collapsible_by_text(context, text):
    collapsibles_count = context.browser.evaluate_script("$('.ui-collapsible').size()")
    for i in range(0, collapsibles_count):
        if text in context.browser.evaluate_script("$('.ui-collapsible').eq(%d).find('.ui-btn-text').eq(0).text()" % i):
            context.browser.execute_script("$('.ui-collapsible').eq(%d).find('.ui-btn-text').eq(0).click()" % i)
            sleep(time_fast)
            return True
    assert False, u'Unable to find "%s" collapsible' % text


@when(u'I click item no.{index} from the "{text}" collapsible list')
def click_item_from_collapsible_list(context, index, text):
    collapsibles_count = context.browser.evaluate_script("$('.ui-collapsible').size()")
    for i in range(0, collapsibles_count):
        if text in context.browser.evaluate_script("$('.ui-collapsible').eq(%d).find('.ui-btn-text').eq(0).text()" % i):
            if not context.browser.evaluate_script("$('.ui-collapsible').eq(%d).hasClass('ui-collapsible-collapsed')" % i):
                if context.browser.evaluate_script("$('.ui-collapsible').eq(%d).find('li').size()" % i) > 0:
                    context.browser.execute_script("$('.ui-collapsible').eq(%d).find('li a').eq(%d).click()" % (i, int(index)))
                    sleep(time_fast)
                    return True
                assert False, u'There is no list in "%s" collapsible' % text
            assert False, u'"%s" collapsible is collapsed"' % text
    assert False, u'Unable to find "%s" collapsible' % text


@then(u'the "{header}" panel should be {state}')
def check_panel_state(context, header, state):
    panels_count = context.browser.evaluate_script("$('.ui-panel').size()")
    for i in range(0, panels_count):
        if context.browser.evaluate_script("$('.ui-panel').eq(%d).find('.ui-title').text()" % i).strip() == header:
            if context.browser.evaluate_script("$('.ui-panel').eq(%d).hasClass('ui-panel-%s')" % (i, state)):
                return True
            assert False, u'Panel "%s" is not "%s"' % (header, state)
    assert False, u'Unable to find "%s" panel' % header    


@then(u'the "{header}" popup should be {state}')
def check_popup_state(context, header, state):
    popups_count = context.browser.evaluate_script("$('.ui-popup-container').size()")
    for i in range(0, popups_count):
        if context.browser.evaluate_script("$('.ui-popup-container').eq(%d).find('.ui-title').text()" % i).strip() == header:
            if context.browser.evaluate_script("$('.ui-popup-container').eq(%d).hasClass('ui-popup-%s')" % (i, state)):
                return True
            assert False, u'Popup "%s" is not "%s"' % (header, state)
    assert False, u'Unable to find "%s" popup' % header


@then(u'the "{text}" collapsible should be {state}')
def check_collapsible_state(context, text, state):
    collapsibles_count = context.browser.evaluate_script("$('.ui-collapsible').size()")
    for i in range(0, collapsibles_count):
        if text in context.browser.evaluate_script("$('.ui-collapsible').eq(%d).find('.ui-btn-text').eq(0).text()" % i):
            if context.browser.evaluate_script("$('.ui-collapsible').eq(%d).hasClass('ui-disabled')" % i):
                if state == 'disabled':
                    return True
            elif state == 'enabled':
                return True
            assert False, u'"%s" collapsible is not "%s"' % (text, state)
    assert False, u'Unable to find "%s" collapsible' % text


@then(u'I should see a list from "{text}" collapsible')
def see_list_from_collapsible(context, text):
    collapsibles_count = context.browser.evaluate_script("$('.ui-collapsible').size()")
    for i in range(0, collapsibles_count):
        if text in context.browser.evaluate_script("$('.ui-collapsible').eq(%d).find('.ui-btn-text').eq(0).text()" % i):
            if not context.browser.evaluate_script("$('.ui-collapsible').eq(%d).hasClass('ui-collapsible-collapsed')" % i):
                if context.browser.evaluate_script("$('.ui-collapsible').eq(%d).find('li').size()" % i) > 0:
                    return True
                assert False, u'There is no list in "%s" collapsible' % text
            assert False, u'"%s" collapsible is collapsed"' % text
    assert False, u'Unable to find "%s" collapsible' % text


@then(u'"{element_id}" should be filled')
def element_is_filled(context, element_id):
    if len(context.browser.evaluate_script("$('#%s').val()" % element_id)) > 0:
        return True
    assert False, "Element has no text"


def rand_str(length=8, chars=string.letters + string.digits):
    return ''.join([choice(chars) for i in range(length)])
