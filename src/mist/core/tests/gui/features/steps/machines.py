from time import sleep, time
from mist.io.tests.gui.features.steps.machines import *
from selenium.common.exceptions import NoSuchElementException
import re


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
