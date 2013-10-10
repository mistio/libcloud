from behave import *
from time import sleep, clock, time
from general_steps import time_fast, time_mid, time_slow, time_vslow


@then(u'I should see Machines menu')
def key_see_keys_menu(context):
    if context.browser.evaluate_script("$('#machines').size()") == 1:
        return True
    assert False, u'Machines menu is not visible'
    
    
@when(u'user with keys, Select Key collapsible should be enabeld')
def machine_select_key_collapsible_enabled(context):
    if 'Select Key' in context.browser.evaluate_script("$('.select-key-collapsible').eq(0).find('span.ui-btn-text').text()"):
        if context.browser.evaluate_script("$('.select-key-collapsible').eq(0).hasClass('ui-disabled')"):
            assert False, u'"Select Key" collapsible is Disabled'
    else:
        print u'\tUser does not have any keys'
    return True


@when(u'I click "{text}" machine button')
def machine_click_machine_button_by_text(context, text):
    machines_count = context.browser.evaluate_script("$('#machines #machines-list li').size()")
    for i in range(machines_count):
        if context.browser.evaluate_script("$('#machines #machines-list li').eq(%d).find('div.ui-btn-text .name').text()" % i) == text:
            context.browser.execute_script("$('#machines #machines-list li').eq(%d).find('div.ui-btn-text .name').click()" % i)
            sleep(1)
            return
    assert False, u'Unable to find machine button'


@when(u'user with keys, click Select Key and select key no.{index}')
def machine_select_key_by_index(context, index):
    if 'Select Key' in context.browser.evaluate_script("$('.select-key-collapsible').eq(0).find('span.ui-btn-text').text()"):
        context.execute_steps(u"""
            When I click the "Select Key" collapsible
            Then I should see a list from "Select Key" collapsible
            When I click item no.%d from "Select Key" collapsible list """ % int(index))
    else:
        print u'\tUser does not have any keys'
    return True    


@when(u'user with no keys, click Generate Key')
def machine_generate_key(context):
    if 'Generate Key' in context.browser.evaluate_script("$('.generate-key-collapsible').eq(0).find('span.ui-btn-text').text()"):
        context.browser.execute_script("$('.generate-key-collapsible').eq(0).find('span.ui-btn-text').click()")
        sleep(time_vslow)
    else:
        print u'\tUser do not have any keys'
    return


@then(u'the launch button should be enabled')
def machine_launch_button_is_enabled(context):
    if context.browser.evaluate_script("$('#create-machine-ok').parent().hasClass('ui-disabled')"):
        assert False, u'Launch button is disabled'


@when(u'user with no keys, Generate Key collapsible should be enabled')
def machine_generate_key_collapsible_enabled(context):
    if 'Generate Key' not in context.browser.evaluate_script("$('.generate-key-collapsible').eq(0).find('span.ui-btn-text').text()"):
        print u'\tUser does not have any keys'
        return
    if not context.browser.find_by_css('.generate-key-collapsible')[0].has_class('.ui-disabled'):
        return
    assert False, u'Collapsible is disabled'

@then(u'the "{machine_text}" state label should say "{label_text}"')
def machine_check_state_label(context, machine_text, label_text):
    machines_count = context.browser.evaluate_script("$('#machines #machines-list li').size()")
    for i in range(machines_count):
        if context.browser.evaluate_script("$('#machines #machines-list li').eq(%d).find('div.ui-btn-text .name').text()" % i) == machine_text:
            if context.browser.evaluate_script("$('#machines #machines-list li').eq(%d).find('.caption-wrapper h3').eq(0).text()" % i) == label_text:
                return True
            assert False, u"Label doesn't say %s" % label_text
    assert False, u'Unable to find %s machine button' % machine_text


@then(u'I should see the "{text}" machine button')
def machine_see_machine_button(context, text):
    machines_count = context.browser.evaluate_script("$('#machines #machines-list li').size()")
    for i in range(machines_count):
        if context.browser.evaluate_script("$('#machines #machines-list li').eq(%d).find('div.ui-btn-text .name').text()" % i) == text:
            return        
    assert False, u'Unable to find %s machine button' % text
    
    
@then(u'I should see the "{text}" machine menu')
def machine_see_machine_menu(context, text):
    if not context.browser.find_by_css('#single-machine-name').value == text:
        assert False, u'Unable to find machine button'


@then(u'the "{machine_text}" state label should say "{label_text}" within {timeout} seconds')
def machine_check_state_label_within_timeout(context, machine_text, label_text, timeout):
    machines_count = context.browser.evaluate_script("$('#machines #machines-list li').size()")
    for i in range(machines_count):
        if context.browser.evaluate_script("$('#machines #machines-list li').eq(%d).find('div.ui-btn-text .name').text()" % i) == machine_text:
            begin = time()
            end = time()
            while end - begin <= int(timeout):
                if context.browser.evaluate_script("$('#machines #machines-list li').eq(%d).find('.caption-wrapper h3').eq(0).text()" % i) == label_text:
                    return True
                end = time()
                sleep(time_vslow)
            assert False, u"Label doesn't say %s" % label_text
    assert False, u'Unable to find %s machine button' % machine_text
    
    
@when(u'I click the X button on the no.{index} tag')
def machine_click_x_to_remove_tag(context, index):
    context.browser.execute_script("$('#tags-wrapper li').eq(0).find('a').click()")
    sleep(time_slow)
    return True

@then(u'I should see {count} tags')
def machine_see_tags(context, count):
    if context.browser.evaluate_script("$('#tags-wrapper li').size()") == int(count):
        return True
    assert False, u'There are not %s tags' % count
    
@then(u'I should see {text} tag')
def machine_see_tags(context, text):
    tags_count = context.browser.evaluate_script("$('#tags-wrapper li').size()") == int(count)
    for i in range(tags_count):
            if context.browser.evaluate_script("$('#machines #machines-list li').eq(%d).find('div.ui-btn-text .name').text()" % i) == machine_text:
                begin = time()
                end = time()
                while end - begin <= int(timeout):
                    if context.browser.evaluate_script("$('#machines #machines-list li').eq(%d).find('.caption-wrapper h3').eq(0).text()" % i) == label_text:
                        sleep(time_fast)
                        return True
                    end = time()
                assert False, u"Label doesn't say %s" % label_text
    assert False, u'There are not %s tags' % count

@then(u'the "{text}" machine should have {count} tags')
def machine_check_number_of_tags(context, text, count):
    machines_count = context.browser.evaluate_script("$('#machines #machines-list li').size()")
    for i in range(machines_count):
        if context.browser.evaluate_script("$('#machines #machines-list li').eq(%d).find('div.ui-btn-text .name').text()" % i) == text:
            if context.browser.evaluate_script("$('#machines #machines-list li').eq(%d).find('.tag').size()" % i) == int(count):
                return True
            assert False, u'"%s" machine does not have %s tags' % (text, count)
    assert False, u'Unable to find %s machine button' % text

@then(u'"{text}" machine should be deleted within {timeout} seconds')
def machine_deleted_within_timeout(context, text, timeout):
    machines_count = context.browser.evaluate_script("$('#machines-list li').size()")
    for i in range(machines_count):
        if context.browser.evaluate_script("$('#machines-list li').eq(%d).find('div.ui-btn-text .name').text()" % i) == text:
            begin = time()
            end = time()
            while end - begin <= int(timeout):
                if not context.browser.evaluate_script("$('#machines-list li').eq(%d).find('div.ui-btn-text .name').text()" % i) == text:
                    new_machines_count = context.browser.evaluate_script("$('#machines-list li').size()")
                    if new_machines_count == machines_count - 1:
                        return True
                end = time()
                sleep(time_vslow)
            assert False, u'"%s" machine is not deleted' % text
    assert False, u'Unable to find %s machine button' % text

@when(u'I type "{text}" in tag input field')
def machine_type_text_in_tag_field(context, text):
   context.browser.find_by_css('#tags-container .ui-input-text input').fill(text)
   return True 

@then(u'the "{text}" machine should be probed within {timeout} seconds')
def machines_machine_is_probed(context, text, timeout):
    machines_count = context.browser.evaluate_script("$('#machines-list li').size()")
    for i in range(machines_count):
        if context.browser.evaluate_script("$('#machines-list li').eq(%d).find('div.ui-btn-text .name').text()" % i) == text:
            begin = time()
            end = time()
            while end - begin <= int(timeout):
                if context.browser.evaluate_script("Mist.backendsController.content[0].machines.content[%d].probed" % i):
                    return True
                end = time()
                sleep(time_vslow)
            assert False, u'"%s" machine is not probed' % text
    assert False, u'Unable to find "%s" machine' % text

@when(u'I click the "{text}" unassociated key')
def machines_click_unassociated_key_by_text(context, text):
    unassociated_keys_count = context.browser.evaluate_script("$('#non-associated-keys li').length")
    for i in range(unassociated_keys_count):
        if context.browser.evaluate_script("$('#non-associated-keys li').eq(%d).text()" % i).strip() == text:
            context.browser.execute_script("$('#non-associated-keys li').eq(%d).find('a').click()" % i)
            sleep(time_fast)
            return True
    assert False, u'Cannot find "%s" unassociated key' % text

@when(u'I click the "{text}" associated key')
def machines_click_associated_key_by_text(context, text):
    associated_keys_count = context.browser.evaluate_script("$('.associated-key').length")
    for i in range(associated_keys_count):
        if text in context.browser.evaluate_script("$('.associated-key').eq(%d).text()" % i).strip():
            context.browser.execute_script("$('.associated-key').eq(%d).find('div').click()" % i)
            sleep(time_fast)
            return True
    assert False, u'Cannot find "%s" associated key' % text


@when(u'"{text}" should be associated with the machine')
def machines_key_should_be_associated(context, text):
    associated_keys_count = context.browser.evaluate_script("$('.associated-key').length")
    for i in range(associated_keys_count):
        if context.browser.evaluate_script("$('.associated-key').eq(%d).text()" % i).strip() == text:
            return True
    assert False, u'"%s" is not associated with the machine' % text

@then(u'"{text}" should be associated with the machine within {timeout} seconds')
def machines_key_should_be_associated_within_timeout(context, text, timeout):
    begin = time()
    end = time()
    while end - begin <= int(timeout):
        associated_keys_count = context.browser.evaluate_script("$('.associated-key').length")
        for i in range(associated_keys_count):
            if context.browser.evaluate_script("$('.associated-key').eq(%d).text()" % i).strip() == text:
                return True
        end = time()
        sleep(time_slow)
    assert False, u'"%s" is not associated with the machine' % text

@then(u'"{text}" should be disassociated from the machine within {timeout} seconds')
def machines_key_should_be_disassociated_within_timeout(context, text, timeout):
    begin = time()
    end = time()
    while end - begin <= int(timeout):
        associated_keys_count = context.browser.evaluate_script("$('.associated-key').length")
        found = False
        for i in range(associated_keys_count):
            if text in context.browser.evaluate_script("$('.associated-key').eq(%d).text()" % i).strip():
                found = True
                break
        if not found:
            return True
        end = time()
        sleep(time_slow)
    assert False, u'"%s" is still associated with the machine' % text
