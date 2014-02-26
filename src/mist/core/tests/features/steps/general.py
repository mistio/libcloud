from mist.io.tests.features.steps import general

from behave import *
from time import sleep
from random import choice

import string

MIST_URL = 'http://127.0.0.1:6543/'
time_fast = 1
time_mid  = 3
time_slow = 5
time_vslow = 7


def rand_str(length=8, chars=string.letters + string.digits):
    return ''.join([choice(chars) for i in range(length)])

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


@when(u'I click my gravatar')
def click_gravatar(context):
    context.browser.find_by_css('#me-btn').click()