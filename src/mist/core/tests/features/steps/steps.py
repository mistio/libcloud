import email
from time import sleep
from random import randrange
from behave import given, when, then

from behaving.web.steps import *
from behaving.mail.steps import *

# Custom files
from backend_steps import*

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
    assert links, u'link not found'
    url = links[0][0]
    context.browser.driver.get(url)


@when(u'I login as admin')
def login_as_admin(context):
    from mist.core.tests.features.environment import ADMIN_EMAIL, ADMIN_PASS
    context.browser.find_by_css('#login-header-link').click()
    context.browser.find_by_css('#login input#email')[0].fill(ADMIN_EMAIL)
    context.browser.find_by_css('#login input#password')[0].fill(ADMIN_PASS)
    context.browser.find_by_css('#login .modal-footer input')[0].click()
    assert context.browser.find_by_css('.logout-placeholder')


@when(u'I visit the management interface')
def visit_management_interface(context):
    context.browser.driver.get(MIST_URL + '/manage')


@when(u'I invite my user')
def invite_my_user(context):
    context.browser.find_by_css('#users-count').click()
    sleep(1)
    context.browser.find_by_css('#mist-invite-users').click()
    sleep(1)
    context.browser.find_by_css('#invitation-emails').fill(context.email)
    context.browser.find_by_css('#invitation-dialog #dialog-confirm-yes').click()


@when(u'I logout')
def logout(context):
    context.browser.driver.get(MIST_URL + '/logout')


@when(u'I set my password')
def password_set(context):
    context.browser.find_by_css('.modal-input input.ui-input-text#password').fill(context.password)
    context.browser.find_by_css('.modal-input input.ui-input-text#password_confirm').fill(context.password)
    context.browser.find_by_css('#pwset .modal-footer input[type=submit]').click()


@when(u'I delete my user')
def delete_my_user(context):
    context.browser.find_by_css('#users-count').click()
    sleep(2)    
    context.browser.find_by_css('#users .ui-input-search input.ui-input-text').fill(context.email)
    sleep(2)
    checkbox = context.browser.find_by_xpath('//li[contains(.,"%s")]//div[@class="ui-checkbox"]/label' % context.email)
    sleep(2)
    checkbox.click()
    sleep(2)
    context.browser.find_by_css('#users-button-delete').click()
    sleep(2)
    context.browser.find_by_css('#dialog-confirm-yes').click()


@when(u'I login as user')
def login_as_user(context):
    context.browser.find_by_css('#login-header-link').click()
    context.browser.find_by_css('#login input#email')[0].fill(context.email)
    context.browser.find_by_css('#login input#password')[0].fill(context.password)
    context.browser.find_by_css('#login .modal-footer input')[0].click()
