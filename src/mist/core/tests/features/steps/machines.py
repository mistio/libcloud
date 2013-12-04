"""  File : machines.py

   When:
       I click "{text}" machine button                                                     |machines_click_machine_button_by_text()
       I type "{text}" in tag input field                                                  |machines_type_text_in_tag_field()
       I click the X button on the no.{index} tag                                          |machines_click_x_to_remove_tag()
       I click the "{text}" unassociated key                                               |machines_click_unassociated_key_by_text()
       I click the "{text}" associated key                                                 |machines_click_associated_key_by_text()

   Then:
       I should see Machines menu                                                          |machines_see_machines_menu() 
       the launch button should be enabled                                                 |machine_launch_button_is_enabled()
       I should see the "{text}" machine button                                            |machines_see_machine_button()
       the "{machine_text}" state label should say "{label_text}" within {timeout} seconds |machines_check_state_label_within_timeout()
       the "{text}" machine should be probed within {timeout} seconds                      |machines_machine_is_probed_within_timeout()
       I should see the "{text}" machine menu                                              |machines_see_machine_menu()
       the "{machine_text}" state label should say "{label_text}"                          |machines_check_state_label()
       I should see {count} tags                                                           |machines_see_tags()
       the "{text}" machine should have {count} tags                                       |machines_check_number_of_tags()
       "{text}" should be associated with the machine within {timeout} seconds             |machines_key_is_associated_within_timeout()
       "{text}" should be disassociated from the machine within {timeout} seconds          |machines_key_is_disassociated_within_timeout()
       
"""
from behave import *
from time import sleep, clock, time
from general import time_fast, time_mid, time_slow, time_vslow


@when(u'I click "{text}" machine button')
def machines_click_machine_button_by_text(context, text):
    machines_count = len(context.browser.find_by_css('#machines #machines-list li'))
    for i in range(machines_count):
        if context.browser.find_by_css('#machines #machines-list li')[i].find_by_css('div.ui-btn-text .name').text == text:
            context.browser.find_by_css('#machines #machines-list li')[i].find_by_css('div.ui-btn-text .name').click()
            sleep(time_fast)
            return
    assert False, u'Unable to find machine button'


@when(u'I type "{text}" in tag input field')
def machines_type_text_in_tag_field(context, text):
   context.browser.find_by_css('#tags-container .ui-input-text input').fill(text)


@when(u'I click the X button on the no.{index} tag')
def machines_click_x_to_remove_tag(context, index):
    context.browser.find_by_css('#tags-wrapper li')[0].find_by_css('a').click()


@when(u'I click the "{text}" unassociated key')
def machines_click_unassociated_key_by_text(context, text):
    unassociated_keys_count = len(context.browser.find_by_css('#non-associated-keys li'))
    for i in range(unassociated_keys_count):
        if context.browser.find_by_css('#non-associated-keys li')[i].text.strip() == text:
            context.browser.find_by_css('#non-associated-keys li')[i].find_by_css('a').first.click()
            sleep(time_fast)
            return
    assert False, u'Cannot find "%s" unassociated key' % text


@when(u'I click the "{text}" associated key')
def machines_click_associated_key_by_text(context, text):
    associated_keys_count = len(context.browser.find_by_css('.associated-key'))
    for i in range(associated_keys_count):
        if text in context.browser.find_by_css('.associated-key')[i].text.strip():
            context.browser.find_by_css('.associated-key')[i].find_by_css('div').first.click()
            sleep(time_fast)
            return
    assert False, u'Cannot find "%s" associated key' % text


@then(u'I should see Machines menu')
def machines_see_machines_menu(context):
    assert len(context.browser.find_by_css('#machines')) == 1, u'Machines menu is not visible'


@then(u'the launch button should be enabled')
def machine_launch_button_is_enabled(context):
    assert context.browser.find_by_css('#create-machine-ok').first['data-disabled'] == 'false', u'Launch button is disabled'


@then(u'I should see the "{text}" machine button')
def machines_see_machine_button(context, text):
    machines_count = len(context.browser.find_by_css('#machines #machines-list li'))
    for i in range(machines_count):
        if context.browser.find_by_css('#machines #machines-list li')[i].find_by_css('div.ui-btn-text .name').text == text:
            return
    assert False, u'Unable to find %s machine button' % text


@then(u'the "{machine_text}" state label should say "{label_text}" within {timeout} seconds')
def machines_check_state_label_within_timeout(context, machine_text, label_text, timeout):
    begin = end = time()
    exce = "Could not find %s or %s is not running" % (machine_text, machine_text)

    while end - begin <= int(timeout):
        try:
            machines_count = len(context.browser.find_by_css('#machines-list li'))
            for i in range(machines_count):
                if context.browser.find_by_css('#machines-list li')[i].find_by_css('div.ui-btn-text .name').text == machine_text:
                    if context.browser.find_by_css('#machines-list li')[i].find_by_css('.caption-wrapper h3').first.text == label_text:
                        return
        except Exception as e:
            end = time()
            sleep(time_vslow)
            context.execute_steps(u"""
            When I click the "Home" button
            When I click the Machines menu button
            """)
            exce = e
    assert False, u"Caught exception %s " % exce


@then(u'the "{text}" machine should be probed within {timeout} seconds')
def machines_machine_is_probed_within_timeout(context, text, timeout):
    machines_count = len(context.browser.find_by_css('#machines-list li'))
    for i in range(machines_count):
        if context.browser.find_by_css('#machines-list li')[i].find_by_css('div.ui-btn-text .name').text == text:
            begin = end = time()
            while end - begin <= int(timeout):
                try:
                    if context.browser.find_by_css('#machines-list li')[i].find_by_css('.ui-li-count').first.has_class('key-icon'):
                        return
                except:
                    pass
                end = time()
                sleep(time_vslow)
            assert False, u'"%s" machine is not probed' % text
    assert False, u'Unable to find "%s" machine' % text


@then(u'I should see the "{text}" machine menu')
def machines_see_machine_menu(context, text):
    if not context.browser.find_by_css('#single-machine-name').value == text:
        assert False, u'Unable to find machine button'


@then(u'the "{machine_text}" state label should say "{label_text}"')
def machines_check_state_label(context, machine_text, label_text):
    machines_count = len(context.browser.find_by_css('#machines #machines-list li'))
    for i in range(machines_count):
        if context.browser.find_by_css('#machines #machines-list li')[i].find_by_css('div.ui-btn-text .name').text == machine_text:
            if context.browser.find_by_css('#machines #machines-list li')[i].find_by_css('.caption-wrapper h3').first.text == label_text:
                return
            assert False, u"Label doesn't say %s" % label_text
    assert False, u'Unable to find %s machine button' % machine_text


@then(u'I should see {count} tags')
def machines_see_tags(context, count):
    assert len(context.browser.find_by_css('#tags-wrapper li')) == int(count), u'There are not %s tags' % count


@then(u'the "{text}" machine should have {count} tags')
def machines_check_number_of_tags(context, text, count):
    machines_count = len(context.browser.find_by_css('#machines #machines-list li'))
    for i in range(machines_count):
        if context.browser.find_by_css('#machines #machines-list li')[i].find_by_css('div.ui-btn-text .name').text == text:
            if len(context.browser.find_by_css('#machines #machines-list li')[i].find_by_css('.tag')) == int(count):
                return
            assert False, u'"%s" machine does not have %s tags' % (text, count)
    assert False, u'Unable to find %s machine button' % text


@then(u'"{text}" should be associated with the machine within {timeout} seconds')
def machines_key_is_associated_within_timeout(context, text, timeout):
    begin = end = time()
    while end - begin <= int(timeout):
        associated_keys_count = len(context.browser.find_by_css('.associated-key'))
        for i in range(associated_keys_count):
            if context.browser.find_by_css('.associated-key')[i].text.strip() == text:
                return True
        end = time()
        sleep(time_slow)
    assert False, u'"%s" is not associated with the machine' % text


@then(u'"{text}" should be disassociated from the machine within {timeout} seconds')
def machines_key_is_disassociated_within_timeout(context, text, timeout):
    begin = end = time()
    while end - begin <= int(timeout):
        associated_keys_count = len(context.browser.find_by_css('.associated-key'))
        found = False
        try:
            for i in range(associated_keys_count):
                if text in context.browser.find_by_css('.associated-key')[i].text.strip():
                    found = True
                    break
            if not found:
                return True
        except:
            pass
        end = time()
        sleep(time_slow)
    assert False, u'"%s" is still associated with the machine' % text
