"""  File : login.py

   When:
       I visit mist.io                                             |login_visit_home_page()
       I click outside of the popup                                |login_click_outside_popup()
       I fill in the sign up form                                  |login_fillin_signup_form()
       I fill in my email                                          |login_fillin_email()
       I click the link in the email I received                    |login_click_link_in_email()
       I fill in my password                                       |login_fillin_password()
       I fill in a random email                                    |login_fill_random_mail()
       I fill in a random password                                 |login_fillin_random_password()

   Then:
       I should receive an email containing "{text}"               |login_receive_email_containing_text() 

   Other:
       When I login as admin                                       |login_login_as_admin()
       When I login as user                                        |login_login_as_user()

"""
import email

from general import rand_str

from behave import *

from behaving.web.steps import *
from behaving.mail.steps import *

MIST_URL = 'http://127.0.0.1:6543'

@when(u'I click outside of the popup')
def login_click_outside_popup(context):
    context.browser.find_by_css('#tos-popup-screen').click()


@when(u'I fill in the sign up form')
def login_fillin_signup_form(context):
    try:
        context.browser.find_by_css('#signup-name').fill(context.name)
        context.browser.find_by_css('#signup-email').fill(context.email)
    except:
        context.browser.execute_script("$('#signup-name').val('%s')" % context.name)
        context.browser.execute_script("$('#signup-email').val('%s')" % context.email)

@when(u'I click the link in the email I received')
def login_click_link_in_email(context):
    mails = context.mail.user_messages(context.email)
    assert mails, u'message not found'
    mail = email.message_from_string(mails[0])
    links = URL_RE.findall(mail.get_payload().replace('=\n', ''))
    assert links, u'link not found'
    url = links[0][0]
    context.browser.driver.get(url)


@when(u'I fill in my password')
def login_fillin_password(context):
    # Log in
    try:
        context.browser.find_by_css('#pwset-password').fill(context.password)
        context.browser.find_by_css('#pwset-confirm').fill(context.password)
        return
    except:
        context.browser.find_by_css('#signin-password').fill(context.password)
        return


@when(u'I fill in my email')
def login_fillin_email(context):
    context.browser.find_by_css('#signin-email').fill(context.email)


@when(u'I click Forgot my password')
def forgot_password_link(context):
    context.browser.find_by_css('#signin-forgot').click()


@when(u'I fill my email for forgotten password')
def fill_email_for_forgotten_password(context):
    context.browser.find_by_css('#pwreset-request-email').fill(context.email)


@when(u'I fill in my new password')
def fill_new_password(context):
    context.browser.find_by_css('#pwreset-password').fill(context.password)
    context.browser.find_by_css('#pwreset-confirm').fill(context.password)


@when(u'I fill in a random email')
def login_fill_random_mail(context):
    context.browser.find_by_css('#signin-email').fill( rand_str() + '@random.com')


@when(u'I fill in a random password')
def login_fillin_random_password(context):
    context.browser.find_by_css('#signin-password').fill(rand_str())


@then(u'I should receive an email containing "{text}"')
def login_receive_email_containing_text(context, text):
    def filter_contents(mail):
        mail = email.message_from_string(mail)
        print mail
        return text in mail.get_payload()
    assert context.mail.user_messages(context.email, filter_contents)


@when(u'I login as admin')
def login_login_as_admin(context):
    from mist.core.tests.features.environment import ADMIN_EMAIL, ADMIN_PASS
    context.execute_steps(u"""
        When I click the "SIGN IN" button
    """)
    context.browser.find_by_css('#signin-email').fill(ADMIN_EMAIL)
    context.browser.find_by_css('#signin-password').fill(ADMIN_PASS)
    context.execute_steps(u"""
        When I click the "Sign in" button
        Then I should see "mist.io"
    """)


@when(u'I sign in for first time')
def sign_in_first_time(context):
    context.browser.find_by_css('#signin-email').fill(context.email)
    context.browser.find_by_css('#signin-password').fill(context.password)


@when(u'I login as "{feature}" admin')
def login_as_feature_admin(context, feature):
    from mist.core.tests.features.environment import ADMIN_EMAIL, ADMIN_PASS
    context.execute_steps(u"""
        When I click the link with text "Log In"
    """)
    context.browser.find_by_css('#signin-email')[2].fill(feature+ADMIN_EMAIL)
    context.browser.find_by_css('#signin-password').fill(feature+ADMIN_PASS)
    context.execute_steps(u"""
        When I click the "Login" button
        Then I should see "mist.io"
    """)


@when(u'I login as user')
def login_login_as_user(context):
    context.execute_steps(u"""
        When I click the link with text "Log In"
        And I fill in my email
        And I fill in my password
        And I click the "Login" button
            Then I should see "mist.io"
    """)
