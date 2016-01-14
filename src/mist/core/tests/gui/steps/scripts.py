from behave import *


@when(u'I rename my script with "{name}" name')
def rename_script(context, name):
    script_name_holder = context.browser.find_element_by_id("script-edit")
    script_name_field = script_name_holder.find_element_by_id("script-edit-new-name")
    script_name_field.clear()
    script_name_field.send_keys(name)


@when(u'I fill a specific script with "{text}" in the script textfield')
def fill_script(context, text):
    script_textarea_holder = context.browser.find_element_by_id("add-script")
    script_textarea = script_textarea_holder.find_element_by_id("url-script-script")
    script_textarea.clear()
    script_textarea.send_keys('#!/bin/bash'+u'\ue007'+text)
