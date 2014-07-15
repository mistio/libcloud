from behave import *
from behaving.mail.steps import *

from random import randrange
from time import sleep

@when(u'I fill in my sign up info')
def sign_up(context):
    name_textfield = context.browser.find_element_by_id("signup-name")
    email_textfield = context.browser.find_element_by_id("signup-email")

    sleep(1)
    name_textfield.send_keys(context.name)
    sleep(1)
    email_textfield.send_keys(context.email)
    sleep(1)

