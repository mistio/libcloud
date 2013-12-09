"""  File : general.py

   When:
       I click the "{button_text}" button                          |click_button_by_text()
       I click the "{button_text}" button in "{parent_header}"     |click_button_by_text_and_parent_header()
       I click the "{text}" collapsible                            |click_collapsible_by_text()
       I click item no.{index} from "{text}" collapsible list      |click_item_from_collapsible_list()

   Then:
       "{header}" panel should be {state}                          |check_panel_state() 
       "{header}" popup should be {state}                          |check_popup_state()
       "{text}" collapsible should be {state}                      |check_collapsible_state()
       I should see a list from "{text}" collapsible               |see_list_from_collapsible()
       "{element_id}" should be filled                             |element_is_filled()
       
   Other:
       Return a random string                                      |rand_str()

   Info:
       panel states: open, closed
       popup states: active, hidden
       collapsible states: enabled, disabled

"""
import string
from behave import *
from time import sleep, time
from random import randrange, choice

time_fast = 1
time_mid  = 3
time_slow = 5
time_vslow = 7

@when(u'I click the "{text}" button')
def general_click_button_by_text(context, text):
    #buttons
    buttons_count = len(context.browser.find_by_css('button'))
    for button_index in range(buttons_count):
        if text in context.browser.find_by_css('button')[button_index].text.strip():
            if context.browser.find_by_css('button')[button_index].text == text:
                context.browser.find_by_css('button')[button_index].click()
                sleep(time_fast)
                return
    
    # ui-btns
    buttons_count = len(context.browser.find_by_css('.ui-btn'))
    for button_index in range(buttons_count):
        if text in context.browser.find_by_css('.ui-btn')[button_index].text.strip():
            if context.browser.find_by_css('.ui-btn')[button_index].find_by_css('.ui-btn-text')[0].text == text:
                if context.browser.find_by_css('.ui-btn')[button_index].find_by_css('input'):
                    context.browser.find_by_css('.ui-btn')[button_index].find_by_css('input').click()
                else:
                    context.browser.find_by_css('.ui-btn')[button_index].click()
                    #context.browser.find_by_css('.ui-btn')[button_index].find_by_css('.ui-btn-text')[0].click()
                sleep(time_fast)
                return
    
    # links
    buttons_count = len(context.browser.find_by_css('.ui-link'))
    for button_index in range(buttons_count):
        if context.browser.find_by_css('.ui-link')[button_index].text == text:
            context.browser.find_by_css('.ui-link')[button_index].click()
            sleep(time_fast)
            return
        
    assert False, u'Could not find %s' % text

    

@when(u'I click the "{button_text}" button in "{parent_header}"')
def click_button_by_text_and_parent_header(context, button_text, parent_header):
    parents_count = context.browser.evaluate_script("$('.ui-header').size()")
    for parent_index in range(0, parents_count):
        if context.browser.evaluate_script("$('.ui-header').eq(%d).find('.ui-title').text()" % parent_index).strip() == parent_header:     
            script_head = "$('.ui-header').eq(%d).parent().find" % parent_index        
            buttons_count = context.browser.evaluate_script(script_head + "('button').size()")
            for button_index in range(0, buttons_count):
                if context.browser.evaluate_script(script_head + "('button').eq(%d).text()" % button_index).strip() == button_text:
                    context.browser.execute_script(script_head + "('button').eq(%d).click()" % button_index) 
                    sleep(time_fast)
                    return True        
            buttons_count = context.browser.evaluate_script(script_head + "('.ui-btn-text').size()")
            for button_index in range(0, buttons_count):
                if context.browser.evaluate_script(script_head + "('.ui-btn-text').eq(%d).text()" % button_index).strip() == button_text:
                    if context.browser.evaluate_script(script_head + "('.ui-btn-text').eq(%d).parent().parent().find('input').size()" % button_index) > 0:
                        context.browser.execute_script(script_head + "('.ui-btn-text').eq(%d).parent().parent().find('input').click()" % button_index)
                    else:
                        context.browser.execute_script(script_head + "('.ui-btn-text').eq(%d).click()" % button_index) 
                    sleep(time_fast)
                    return True         
            assert False, u'Unable to find "%s" button in "%s" parent' % (button_text, parent_header)     
    assert False, u'Unable to find "%s" parent' % parent_header


@when(u'I click the "{text}" collapsible')
def general_click_collapsible_by_text(context, text):
    collapsibles_count = len(context.browser.find_by_css('.ui-collapsible'))
    for collapsible_index in range(collapsibles_count):
        if text in context.browser.find_by_css('.ui-collapsible')[collapsible_index].find_by_css('.ui-btn-text').text:
            context.browser.find_by_css('.ui-collapsible')[collapsible_index].find_by_css('.ui-btn-text').click()
            return
    assert False, u'Unable to find "%s" collapsible' % text


@when(u'I click item no.{index} from "{text}" collapsible list')
def click_item_from_collapsible_list(context, index, text):
    collapsibles_count = len(context.browser.find_by_css('.ui-collapsible'))
    for collapsible_index in range(collapsibles_count):
        if text in context.browser.find_by_css('.ui-collapsible')[collapsible_index].find_by_css('.ui-btn-text').text:
            if not context.browser.find_by_css('.ui-collapsible')[collapsible_index].has_class('ui-collapsible-collapsed'):
                list_items_count = len(context.browser.find_by_css('.ui-collapsible')[collapsible_index].find_by_css('li'))
                if list_items_count > 0:
                    if list_items_count > int(index):
                        context.browser.find_by_css('.ui-collapsible')[collapsible_index].find_by_css('li a')[int(index)].click()
                        return
                    assert False, u'Index is out of range : (0, %s)' % index
                assert False, u'There is no list in "%s" collapsible' % text
            assert False, u'"%s" collapsible is collapsed"' % text
    assert False, u'Unable to find "%s" collapsible' % text


@when(u'I click "{item_text}" from "{text}" collapsible list')
def click_item_from_collapsible_list(context, item_text, text):
    collapsibles_count = len(context.browser.find_by_css('.ui-collapsible'))
    for collapsible_index in range(collapsibles_count):
        if text in context.browser.find_by_css('.ui-collapsible')[collapsible_index].find_by_css('.ui-btn-text').text:
            if not context.browser.find_by_css('.ui-collapsible')[collapsible_index].has_class('ui-collapsible-collapsed'):
                list_items_count = len(context.browser.find_by_css('.ui-collapsible')[collapsible_index].find_by_css('li'))
                if list_items_count > 0:
                    items_count = len(context.browser.find_by_css('.ui-collapsible')[collapsible_index].find_by_css('li a'))
                    for item_index in range(items_count):
                        if context.browser.find_by_css('.ui-collapsible')[collapsible_index].find_by_css('li a')[int(item_index)].text == item_text:
                            context.browser.find_by_css('.ui-collapsible')[collapsible_index].find_by_css('li a')[int(item_index)].click()
                            return
                    assert False, u'There is no item "%s"' % item_text
                assert False, u'There is no list in "%s" collapsible' % text
            assert False, u'"%s" collapsible is collapsed"' % text
    assert False, u'Unable to find "%s" collapsible' % text


@when(u'I type "{text}" in "{label_text}" field')
def type_text_in_field(context, text, label_text):
    labels_count = len(context.browser.find_by_css('label.ui-input-text'))
    for label_index in range(labels_count):
        if context.browser.find_by_css('label.ui-input-text')[label_index].text == label_text:
            context.browser.find_by_css('label.ui-input-text + div > input')[label_index].fill(text)
            return
    assert False, u'Can\'t find "%s" field' % label_text


@when(u'I wait until "{header}" popup is {state}')
def check_popup_state(context, header, state):
    popups_count = context.browser.evaluate_script("$('.ui-popup-container').size()")
    for i in range(popups_count):
        if context.browser.evaluate_script("$('.ui-popup-container').eq(%d).find('.ui-title').text()" % i).strip() == header:
            while True:
                if context.browser.evaluate_script("$('.ui-popup-container').eq(%d).hasClass('ui-popup-%s')" % (i, state)):
                    return True
                sleep(time_slow)
    assert False, u'Unable to find "%s" popup' % header


@then(u'"{text}" panel should be {state}')
def check_panel_state(context, text, state):
    panels_count = len(context.browser.find_by_css('.ui-panel'))
    for panel_index in range(panels_count):
        if context.browser.find_by_css('.ui-panel')[panel_index].find_by_css('.ui-header').text.strip() == text:
            if context.browser.find_by_css('.ui-panel')[panel_index].has_class('ui-panel-%s' % state):
                return
            assert False, u'"%s" panel is not %s' % (text, state)
    assert False, u'Unable to find "%s" panel' % text


@then(u'"{text}" popup should be {state}')
def check_popup_state(context, text, state):
    popups_count = len(context.browser.find_by_css('.ui-popup-container'))
    for popup_index in range(popups_count):
        try:
            if context.browser.find_by_css('.ui-popup-container')[popup_index].find_by_css('.ui-title').text.strip() == text:
                if context.browser.find_by_css('.ui-popup-container')[popup_index].has_class('ui-popup-%s' % state):
                    return
                assert False, u'"%s" popup is not %s' % (text, state)
        except:
            pass
    assert False, u'Unable to find "%s" popup' % text


@then(u'"{text}" collapsible should be {state}')
def check_collapsible_state(context, text, state):
    collapsibles_count = context.browser.evaluate_script("$('.ui-collapsible').size()")
    for i in range(0, collapsibles_count):
        col_text = context.browser.evaluate_script("$('.ui-collapsible').eq(%d).find('.ui-btn-text').eq(0).text()" % i)
        if text in col_text:
            if context.browser.evaluate_script("$('.ui-collapsible').eq(%d).hasClass('ui-disabled')" % i):
                if state == 'disabled':
                    return True
            elif state == 'enabled':
                return True
            assert False, u'"%s" collapsible is not "%s"' % (text, state)
    assert False, u'Unable to find "%s" collapsible' % text


@then(u'I should see a list from "{text}" collapsible')
def see_list_from_collapsible(context, text):
    collapsibles_count = len(context.browser.find_by_css('.ui-collapsible'))
    for collapsible_index in range(collapsibles_count):
        if text in context.browser.find_by_css('.ui-collapsible')[collapsible_index].find_by_css('.ui-btn-text').text:
            if not context.browser.find_by_css('.ui-collapsible')[collapsible_index].has_class('ui-collapsible-collapsed'):
                if len(context.browser.find_by_css('.ui-collapsible')[collapsible_index].find_by_css('li')) > 0:
                    return
                assert False, u'There is no list in "%s" collapsible' % text
            assert False, u'"%s" collapsible is collapsed"' % text
    assert False, u'Unable to find "%s" collapsible' % text

@then(u'"{label_text}" field should be filled')
def field_is_filled(context, label_text):
    labels_count = context.browser.evaluate_script("$('label.ui-input-text').size()")
    for label_index in range(0, labels_count):
        if context.browser.evaluate_script("$('label.ui-input-text').eq(%d).text()" % label_index) == label_text:
            if context.browser.evaluate_script("$('label.ui-input-text').eq(%d).next().find('input').size()" % label_index) == 1:
                if len(context.browser.evaluate_script("$('label.ui-input-text').eq(%d).next().find('input').val()" % label_index)) > 0:
                    sleep(time_fast)
                    return True
                assert False, u'Field "%s" is empty' % label_text
            else:
                if len(context.browser.evaluate_script("$('label.ui-input-text').eq(%d).next().val()" % label_index)) > 0:
                    sleep(time_fast)
                    return True
                assert False, u'Field "%s" is empty' % label_text
            return True
    assert False, u'Can\'t find "%s" field' % label_text


def rand_str(length=8, chars=string.letters + string.digits):
    return ''.join([choice(chars) for i in range(length)])


@when(u'I click the {text} menu button')
def click_menu_button(context, text):
    index = -1
    if text == "Machines":
        index = 0
    elif text == "Images":
        index = 1
    elif text == "Keys":
        index = 2
    
    context.browser.find_by_css('#home-menu li a')[index].click()
    sleep(time_slow)
