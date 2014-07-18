import email

from behave import *
from behaving.mail.steps import *

from mist.core import config
from mist.core.model import User, Plan
from mist.core.helpers import user_from_email

from random import randrange
from time import sleep, time


@given(u'I am logged in to mist.io')
def given_logged_in(context):
    context.browser.get(context.mist_url)
    try:
        splash = context.browser.find_element_by_id("splash")
        return
    except:
        context.execute_steps(u"""
    When I visit the splash page
    And I wait for 5 seconds
    And I click the "SIGN IN" button in the splash page
    And I log in to mist.io
    And I wait for 2 seconds
        """)


@when(u'I log in to mist.io')
def given_logged_in(context):
    email_input = context.browser.find_element_by_id("signin-email")
    email_input.send_keys(context.email)

    password_input = context.browser.find_element_by_id("signin-password")
    password_input.send_keys(context.password1)

    button = context.browser.find_element_by_id("signin-button")
    button.click()

@given(u'Test user is added')
def given_user(context):
    user = User()
    user.email = context.email
    user.first_name = "Atheofovos"
    user.last_name = "Gkikas"
    user.status = 'confirmed'
    user.feedback.company_name = "mist.io"
    user.role = 'Admin'


    plan = Plan()
    plan.title = 'Startup'
    plan.machine_limit = 20
    plan.isTrial = True
    user.plans.append(plan)

    user.create()
    user.set_password(context.password1)


@when(u'I fill in my sign up info')
def sign_up(context):
    name_textfield = context.browser.find_element_by_id("signup-name")
    email_textfield = context.browser.find_element_by_id("signup-email")

    sleep(1)
    name_textfield.send_keys(context.name)
    sleep(1)
    email_textfield.send_keys(context.email)
    sleep(1)


@when(u'I click the link in the email I received')
def login_click_link_in_email(context):
    mails = context.mail.user_messages(context.email)
    assert mails, u'message not found'
    mail = email.message_from_string(mails[0])
    links = URL_RE.findall(mail.get_payload().replace('=\n', ''))
    assert links, u'link not found'
    url = links[0]
    # import ipdb
    # ipdb.set_trace()
    context.browser.get(url)


@when(u'I set the password')
def set_password(context):
    first_textfield = context.browser.find_element_by_id("pwset-password")
    second_textfield = context.browser.find_element_by_id("pwset-confirm")

    first_textfield.send_keys(context.password1)
    sleep(1)
    second_textfield.send_keys(context.password1)
    sleep(1)


@when(u'I reset the password')
def set_password(context):
    first_textfield = context.browser.find_element_by_id("pwreset-password")
    second_textfield = context.browser.find_element_by_id("pwreset-confirm")

    first_textfield.send_keys(context.password2)
    sleep(1)
    second_textfield.send_keys(context.password2)
    sleep(1)


@when(u'I click that I forgot my password')
def click_forgot_password(context):
    link = context.browser.find_element_by_id("signin-forgot")
    link.click()


@when(u'I fill in my email for password reset')
def fill_email_for_reset(context):
    textfield = context.browser.find_element_by_id("pwreset-request-email")
    textfield.send_keys(context.email)


@when(u'I click the Gravatar')
def click_gravatar(context):
    gravatar = context.browser.find_element_by_id("me-btn")
    gravatar.click()