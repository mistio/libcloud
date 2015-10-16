import email

from time import sleep, time

from behave import *
from behaving.mail.steps import *
from mist.core.model import User, Plan
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from mist.io.tests.gui.features.steps.general import *


@when(u'I open the {kind} popup')
def open_login_popup(context, kind):
    if kind.lower() not in ['login', 'signup']:
        raise ValueError('No such popup in the landing page')
    if kind.lower() == 'login':
        popup_id = 'modalLogin'
    else:
        popup_id = 'modalRegister'
    if kind == 'login':
        button_collapse = context.browser.find_element_by_class_name('button-collapse')
        if button_collapse.is_displayed():
            button_collapse.click()
            timeout = time() + 3
            nav = context.browser.find_element_by_id("nav-mobile")
            while time() < timeout:
                if nav.value_of_css_property('right') == '0px':
                    break
                assert time() + 1 < timeout, "Right side nav menu hasn't " \
                                             "appeared after 3 seconds"
                sleep(1)

        button_collection = context.browser.find_elements_by_class_name("btn")
        click_button_from_collection(context, "sign in", button_collection,
                                     error_message="Could not find sign in "
                                                   "button in the landing page")
    else:
        button_collection = context.browser.find_elements_by_class_name("btn-large")
        click_button_from_collection(context, "get started", button_collection,
                                     error_message="Could not find get started "
                                                   "button in the landing page")

    try:
        WebDriverWait(context.browser, 10).until(
            EC.visibility_of_element_located((By.ID, popup_id)))
    except TimeoutException:
        raise TimeoutException("Sign in popup did not appear after 10 seconds")

    try:
        WebDriverWait(context.browser, 4).until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, "#%s .email-btn" % popup_id)))
    except TimeoutException:
        raise TimeoutException("Email button did not appear after 4 seconds")

    try:
        WebDriverWait(context.browser, 4).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "#%s .email-btn" % popup_id)))
    except TimeoutException:
        raise TimeoutException("Email button did not become clickable after "
                               "4 seconds")
    sleep(1)


@then("I click the {text} button in the landing page popup")
def click_button_in_landing_page(context, text):
    if text.lower() not in ['email', 'google', 'github', 'sign in']:
        raise ValueError('This button does not exist in the landing page popup')
    reg_popup = None
    login_popup = None
    try:
        reg_popup = context.browser.find_element_by_id("modalRegister")
        if reg_popup.is_displayed():
            click_button_from_collection(context, text, reg_popup.find_elements_by_class_name('btn-large'))
            sleep(1)
            return
    except NoSuchElementException:
        pass
    try:
        login_popup = context.browser.find_element_by_id('modalLogin')
        if login_popup.is_displayed():
            click_button_from_collection(context, text, login_popup.find_elements_by_class_name('btn-large'))
            sleep(1)
            return
    except NoSuchElementException:
        pass
    assert False, "Could not find any popups in the landing page"


@then(u'I enter my {kind} credentials')
def enter_login_creds(context, kind):
    if kind.lower() not in ['login', 'signup']:
        raise ValueError("Cannot input %s credentials" % kind)

    if kind.lower() == 'login':
        email_input = context.browser.find_element_by_id("signin-email")
        clear_input_and_send_keys(email_input, context.mist_config['EMAIL'])
        password_input = context.browser.find_element_by_id("signin-password")
        clear_input_and_send_keys(password_input, context.mist_config['PASSWORD1'])
    else:
        email_input = context.browser.find_element_by_id("signup-email")
        clear_input_and_send_keys(email_input, context.mist_config['EMAIL'])
        name_input = context.browser.find_element_by_id("signup-name")
        clear_input_and_send_keys(name_input, context.mist_config['NAME'])


def clear_input_and_send_keys(input, text):
    end_time = time() + 5
    while time() < end_time:
        while input.get_attribute('value') != '':
            input.send_keys(u'\ue003')
        input.send_keys(text)
        if input.get_attribute('value') != text:
            assert time() + 1 > end_time, "Could value %s in input" % text
            sleep(1)
        else:
            break


@given(u'I am logged in to mist.core')
def given_logged_in(context):
    if not i_am_in_homepage(context):
        context.execute_steps(u'When I visit mist.core')

    try:
        context.browser.find_element_by_id("top-signup-button")
        context.execute_steps(u"""
            When I open the login popup
            Then I click the email button in the landing page popup
            And I enter my login credentials
            And I click the sign in button in the landing page popup
        """)
    except NoSuchElementException:
        try:
            context.browser.find_element_by_id("splash")
        except NoSuchElementException:
            raise NoSuchElementException("I am not in the landing page or the"
                                         " home page")
    wait_for_splash_to_load(context)


@given(u'I am not logged in to mist.core')
def given_not_logged_in(context):
    if context.browser.current_url == context.mist_config['MIST_URL']:
        return
    if not str(context.browser.current_url).startswith(
            context.mist_config['MIST_URL']):
        context.execute_steps(u'When I visit mist.core')
    try:
        context.browser.find_element_by_id("splash")
        context.execute_steps(u"Then I wait for the mist.io splash page to load")
    except NoSuchElementException:
        pass
    try:
        gravatar = context.browser.find_element_by_id("me-btn")
        context.execute_steps(u"Then I logout")
    except NoSuchElementException:
        pass


@then(u'I logout')
def logout(context):
    context.execute_steps(u"""
        When I click the Gravatar
        And I click the button "Logout"
    """)
    try:
        WebDriverWait(context.browser, 4).until(
            EC.element_to_be_clickable((By.ID, "top-signup-button")))
    except TimeoutException:
        raise TimeoutException("Landing page has not appeared after 5 seconds")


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
    user_popup = context.browser.find_element_by_id('user-menu-popup-popup')
    gravatar = context.browser.find_element_by_id("me-btn")
    for i in range(0, 2):
        gravatar.click()
        while 'ui-popup-hidden' in user_popup.get_attribute('class'):
            sleep(1)
        if 'ui-popup-hidden' not in user_popup.get_attribute('class'):
            return
        assert i != 1, "I clicked the gravatar button twice but the user menu" \
                       "did not appear :("
