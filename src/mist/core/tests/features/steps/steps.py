import email

from time import sleep
from random import random

from behave import given, when, then

from behaving.web.steps import *
from behaving.mail.steps import *


MIST_URL = 'http://localhost:6543'


@given(u'a random email')
def generate_random_email(context):
    context.email = "test%d@mist.io" % int(random()*100000)  
    
@when(u'I visit mist.io')
def visit_home_page(context):
    context.browser.visit(MIST_URL)
    
@when(u'I click on the sign up button')
def click_signup(context):
    context.browser.find_by_css('#top-signup-button').click()

@when(u'I fill in my email')
def fillin_email(context):
    context.browser.fill('email',context.email)
    context.browser.find_by_css('#signup-button').click()

@then(u'I should receive an email containing "{text}"')
def should_receive_email_containing_text(context, text):

    def filter_contents(mail):
        mail = email.message_from_string(mail)
        return text in mail.get_payload()

    assert context.mail.user_messages(context.email, filter_contents)

@when(u'I click the link in the email I received')
def click_link_in_email(context):
    mails = context.mail.user_messages(context.email)
    assert mails, u'message not found'
    mail = email.message_from_string(mails[0])
    links = URL_RE.findall(mail.get_payload().replace('=\n', ''))
    print "links: %s" % links
    assert links, u'link not found'
    url = links[0][0]
    print url
    context.browser.visit(url)