import email

from time import sleep, time

from behave import *
from behaving.mail.steps import *
from selenium.common.exceptions import WebDriverException

from mist.core.model import User, Plan


@when(u'I log in to mist.io')
def log_in(context):
    """
    First wait for the popup to appear and then
    input the creds of the test user in the sign in popup
    and click the Sign in button
    """
    signin_popup = context.browser.find_element_by_id('signin-popup')
    end_time = time() + 5
    while time() < end_time and \
            signin_popup.value_of_css_property("width") == '1px':
        sleep(1)

    assert signin_popup.value_of_css_property("width") != '1px', \
        u'Sign in popup has not appeared yet'

    email_input = context.browser.find_element_by_id("signin-email")
    email_input.send_keys(context.mist_config['EMAIL'])

    password_input = context.browser.find_element_by_id("signin-password")
    password_input.send_keys(context.mist_config['PASSWORD1'])

    button = context.browser.find_element_by_id("signin-button")
    try:
        button.click()
    except WebDriverException:
        # this exception happens when the click happens too fast
        # and the button hasn't had time to become activated
        max_time = time() + 5
        while time() < max_time:
            if 'ui-state-disabled' not in button.get_attribute("class"):
                break
            sleep(1)
        # if the button click produces an exception again then something
        # else is wrong and the exception is left to propagate
        button.click()


@given(u'I am logged in to mist.io')
def given_logged_in(context):
    current_url = str(context.browser.current_url)
    mist_url = context.mist_config['MIST_URL']
    if not current_url.startswith(mist_url):
        context.execute_steps(u'When I visit mist.io')
    elif current_url.startswith(mist_url) and not (current_url.endswith("#") or
                                                   current_url.endswith(mist_url)):
        context.execute_steps(u'When I visit mist.io')
    try:
        context.browser.find_element_by_id("splash")
        context.execute_steps(
            u'Then I wait for the mist.io splash page to load')
        return
    except:
        context.execute_steps(u"""
            When I click the "SIGN IN" button in the splash page
            And I log in to mist.io
            Then I wait for the mist.io splash page to load
        """)


@given(u'I am not logged in to mist.io')
def given_not_logged_in(context):
    if not str(context.browser.current_url).startswith(
            context.mist_config['MIST_URL']):
        context.execute_steps(u'When I visit mist.io')
    try:
        context.browser.find_element_by_id("splash")
        context.execute_steps(u"""
            Then I wait for the mist.io splash page to load
            And I logout
        """)
        return
    except:
        pass


@then(u'I logout')
def logout(context):
    context.execute_steps(u"""
        When I click the Gravatar
        When I click the button "Logout"
        And I wait for 5 seconds
        Then I should see a button that contains "TRY NOW FOR FREE"
    """)


@given(u'Test user is added')
def given_user(context):
    user = User()
    user.email = context.mist_config['EMAIL']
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
    user.set_password(context.mist_config['PASSWORD1'])


@when(u'I fill in my sign up info')
def sign_up(context):
    name_textfield = context.browser.find_element_by_id("signup-name")
    email_textfield = context.browser.find_element_by_id("signup-email")

    sleep(1)
    name_textfield.send_keys(context.mist_config['NAME'])
    sleep(1)
    email_textfield.send_keys(context.mist_config['EMAIL'])
    sleep(1)


@when(u'I click the link in the email I received')
def login_click_link_in_email(context):
    mails = context.mail.user_messages(context.mist_config['EMAIL'])
    assert mails, u'message not found'
    mail = email.message_from_string(mails[0])
    links = URL_RE.findall(mail.get_payload().replace('=\n', ''))
    assert links, u'link not found'
    url = links[0]
    context.browser.get(url)


@when(u'I set the password')
def set_password(context):
    first_textfield = context.browser.find_element_by_id("pwset-password")
    second_textfield = context.browser.find_element_by_id("pwset-confirm")
    first_textfield.send_keys(context.mist_config['PASSWORD1'])
    sleep(1)
    second_textfield.send_keys(context.mist_config['PASSWORD1'])
    sleep(1)


@when(u'I reset the password')
def set_password(context):
    first_textfield = context.browser.find_element_by_id("pwreset-password")
    second_textfield = context.browser.find_element_by_id("pwreset-confirm")
    first_textfield.send_keys(context.mist_config['PASSWORD2'])
    sleep(1)
    second_textfield.send_keys(context.mist_config['PASSWORD2'])
    sleep(1)


@when(u'I click that I forgot my password')
def click_forgot_password(context):
    link = context.browser.find_element_by_id("signin-forgot")
    link.click()


@when(u'I fill in my email for password reset')
def fill_email_for_reset(context):
    textfield = context.browser.find_element_by_id("pwreset-request-email")
    textfield.send_keys(context.mist_config['EMAIL'])


@when(u'I click the Gravatar')
def click_gravatar(context):
    gravatar = context.browser.find_element_by_id("me-btn")
    gravatar.click()
