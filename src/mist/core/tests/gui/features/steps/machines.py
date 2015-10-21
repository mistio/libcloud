from time import sleep, time
from mist.io.tests.gui.features.steps.machines import *


@when(u'I remove previous tags')
def remove_previous_tags(context):
    tags_popup = context.browser.find_element_by_id("machine-tags-popup")
    tags_list = tags_popup.find_element_by_class_name("ui-listview")

    tags = tags_list.find_elements_by_tag_name("button")

    if tags:
        for tag in tags:
            tag.click()
            sleep(10)
    return


@when(u'I fill in the "{text}" tag name')
def fill_tag_name(context, text):
    tags_popup = context.browser.find_element_by_id("machine-tags-popup")
    tag_field = tags_popup.find_element_by_tag_name("input")

    tag_field.send_keys(text)
    return


@then(u'"{machine_name}" should have the "{tag_name}" tag')
def assert_tag_added(context, machine_name, tag_name):
    machine = get_machine(context, machine_name)

    if tag_name in machine.text:
        return
    else:
        assert False, u'%s machine has no %s tag' % (machine_name, tag_name)


@when(u'I remove previous rules')
def remove_previous_rules(context):
    while True:
        rules = context.browser.find_elements_by_class_name("delete-rule-button")

        if rules:
            rule = rules[0]
            position = rule.location
            context.browser.execute_script("window.scrollTo(0, %s)" % position['y'])
            rule.click()
            sleep(5)
        else:
            break

    return


@when(u'I fill "{value}" as rule value')
def rule_value(context, value):
    value_input = context.browser.find_element_by_class_name("rule-value")
    value_input.send_keys(u'\ue003')
    value_input.send_keys(value)


@when(u'I focus on the "Add Rule" button')
def focus_on_add_rule(context):
    button = context.browser.find_element_by_id("add-metric-btn")
    position = button.location
    context.browser.execute_script("window.scrollTo(0, %s)" % position['y'])
    return



@when(u'I give a "{name}" name for my custom metric')
def fill_metric_mame(context,name):
    textfield = context.browser.find_element_by_id("custom-plugin-name")
    my_metric_name = name
    for letter in my_metric_name:
        textfield.send_keys(letter)


@when(u'I give a default script for python script')
def fill_default_script(context):
    textfield = context.browser.find_element_by_id("custom-plugin-script")
    textfield.clear()
    my_script ="import time\n\ntry:\n    from urllib2 import urlopen \n\n" \
               "except ImportError:\n    from urllib import urlopen\n" \
               "URL = 'https://mist.io'\n\n" \
               "TEXT = 'GOVERN YOUR CLOUDS'\nCHECK_TIMES = 10\nRESULT = -1\n\n" \
               "def read():\n    global CHECK_TIMES\n    global RESULT\n" \
               "    if CHECK_TIMES < 10:\n        CHECK_TIMES += 1\n        return RESULT\n" \
               "    CHECK_TIMES = 0\n\n    start=time.time()\n    try:\n" \
               "        nf=urlopen(URL)\n    except:\n        RESULT = -1\n" \
               "        return RESULT\n    page=nf.read()\n    end=time.time()\n" \
               "    nf.close()\n    if TEXT in page:\n        RESULT = end - start\n" \
               "    else:\n        RESULT =  -1\n    return RESULT"
    for letter in my_script:
        textfield.send_keys(letter)


