from behaving.mail.steps import *

from mist.io.tests.gui.features.steps.general import *
from mist.io.tests.helpers.selenium_utils import choose_driver
from mist.core.tests.gui.steps.machines import focus_on_element
import shutil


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
    else:
        button_collection = context.browser.find_elements_by_class_name("btn-large")
        click_button_from_collection(context, "get started", button_collection,
                                     error_message="Could not find get started "
                                                   "button in the landing page")

        try:
            WebDriverWait(context.browser, 10).until(
                EC.visibility_of_element_located((By.ID, popup_id)))
        except TimeoutException:
            raise TimeoutException("Sign up popup did not appear after 10 seconds")

        try:
            WebDriverWait(context.browser, 4).until(
                EC.visibility_of_element_located((By.LINK_TEXT, "SIGN UP")))
        except TimeoutException:
            raise TimeoutException("Signup button did not appear after 4 seconds")

        try:
            WebDriverWait(context.browser, 4).until(
                EC.element_to_be_clickable((By.LINK_TEXT, "SIGN UP")))
        except TimeoutException:
            raise TimeoutException("Signup button did not become clickable after "
                                   "4 seconds")
    sleep(1)


@step("I click the {text} button in the landing page popup")
def click_button_in_landing_page(context, text):
    if text.lower() not in ['email', 'google', 'github', 'sign in', 'sign up'
                            , 'submit', 'forgot password',
                            'reset_password_email_submit', 'reset_pass_submit']:
        raise ValueError('This button does not exist in the landing page popup')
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
            if text.lower() == 'forgot password':
                click_button_from_collection(context, text,
                                             login_popup.find_elements_by_class_name('modal-trigger'))
            else:
                click_button_from_collection(context, text,
                                             login_popup.find_elements_by_class_name('btn-large'))
            sleep(1)
            return
    except NoSuchElementException:
        pass
    try:
        password_set_popup = context.browser.find_element_by_id('modalPasswordSet')
        if password_set_popup.is_displayed():
            click_button_from_collection(context, text,
                                         password_set_popup.find_elements_by_class_name('btn-large'))
            sleep(1)
            return
    except NoSuchElementException:
        pass
    try:
        if text == 'reset_password_email_submit':
            text = 'submit'
        password_reset_email_popup = context.browser.find_element_by_id('modalPasswordRequest')
        if password_reset_email_popup.is_displayed():
            click_button_from_collection(context, text,
                                         password_reset_email_popup.find_elements_by_class_name('btn-large'))
            sleep(1)
            return
    except NoSuchElementException:
        pass
    try:
        if text == 'reset_pass_submit':
            text = 'submit'
        password_reset_email_popup = context.browser.find_element_by_id('modalPasswordReset')
        if password_reset_email_popup.is_displayed():
            click_button_from_collection(context, text,
                                         password_reset_email_popup.find_elements_by_class_name('btn-large'))
            sleep(1)
            return
    except NoSuchElementException:
        pass
    assert False, "Could not find any popups in the landing page"


@step(u'I enter my {kind} credentials for {action}')
def enter_creds(context, kind, action):
    kind = kind.lower()
    action = action.lower()
    if action not in ['login', 'signup', 'signup_password_set',
                      'password_reset_request', 'password_reset']:
        raise ValueError("Cannot input %s credentials" % action)
    if kind not in ['standard', 'alt', 'rbac_owner', 'rbac_member'] and not kind.startswith('invalid'):
        raise ValueError("No idea what %s credentials are" % kind)
    if action == 'login':
        try:
            WebDriverWait(context.browser, 4).until(
                EC.visibility_of_element_located((By.ID, "signin-email")))
        except TimeoutException:
            raise TimeoutException("Email input did not appear after 4 seconds")
        email_input = context.browser.find_element_by_id("signin-email")
        if kind == 'invalid_email':
            clear_input_and_send_keys(email_input,
                                      context.mist_config['EMAIL'][:-3])
        elif kind == 'rbac_owner':
            clear_input_and_send_keys(email_input,
                                      context.mist_config['RBAC_OWNER_EMAIL'])
        elif kind == 'rbac_member':
            clear_input_and_send_keys(email_input,
                                      context.mist_config['RBAC_MEMBER_EMAIL'])
        else:
            clear_input_and_send_keys(email_input, context.mist_config['EMAIL'])
        password_input = context.browser.find_element_by_id("signin-password")
        if kind == 'alt':
            clear_input_and_send_keys(password_input,
                                      context.mist_config['PASSWORD2'])
        elif kind == 'rbac_owner':
            clear_input_and_send_keys(password_input,
                                      context.mist_config['RBAC_OWNER_PASSWORD'])
        elif kind == 'rbac_member':
            clear_input_and_send_keys(password_input,
                                      context.mist_config['RBAC_MEMBER_PASSWORD'])
        elif kind == 'invalid_no_password':
            clear_input_and_send_keys(password_input, '')
        else:
            clear_input_and_send_keys(password_input,
                                      context.mist_config['PASSWORD1'])
    elif action == 'signup':
        try:
            WebDriverWait(context.browser, 4).until(
                EC.visibility_of_element_located((By.ID, "signup-email")))
        except TimeoutException:
            raise TimeoutException("Email input did not appear after 4 seconds")
        email_input = context.browser.find_element_by_id("signup-email")
        clear_input_and_send_keys(email_input, context.mist_config['EMAIL'])
        name_input = context.browser.find_element_by_id("signup-name")
        clear_input_and_send_keys(name_input, context.mist_config['NAME'])
    elif action == 'password_reset_request':
        try:
            WebDriverWait(context.browser, 4).until(
                EC.visibility_of_element_located((By.CSS_SELECTOR, "#passwordRequestForm input")))
        except TimeoutException:
            raise TimeoutException("Email input did not appear after 4 seconds")
        email_input = context.browser.find_element_by_css_selector('#passwordRequestForm input')
        clear_input_and_send_keys(email_input, context.mist_config['EMAIL'])
    elif action == 'password_reset':
        try:
            WebDriverWait(context.browser, 4).until(
                EC.visibility_of_element_located((By.ID, "reset_password")))
        except TimeoutException:
            raise TimeoutException("Password input did not appear after 4 "
                                   "seconds")
        pass_input = context.browser.find_element_by_id('reset_password')
        pass_confirm_input = context.browser.find_element_by_id('reset_confirm_password')
        if kind == 'alt':
            clear_input_and_send_keys(pass_input,
                                      context.mist_config['PASSWORD2'])
            clear_input_and_send_keys(pass_confirm_input,
                                      context.mist_config['PASSWORD2'])
        else:
            clear_input_and_send_keys(pass_input,
                                      context.mist_config['PASSWORD1'])
            clear_input_and_send_keys(pass_confirm_input,
                                      context.mist_config['PASSWORD1'])
    elif action == 'signup_password_set':
        try:
            WebDriverWait(context.browser, 4).until(
                EC.visibility_of_element_located((By.ID, "password")))
        except TimeoutException:
            raise TimeoutException("Password input did not appear after 4 "
                                   "seconds")
        first_textfield = context.browser.find_element_by_id("password")
        second_textfield = context.browser.find_element_by_id("confirm_password")
        if kind == 'alt':
            clear_input_and_send_keys(first_textfield,
                                      context.mist_config['PASSWORD2'])
            clear_input_and_send_keys(second_textfield,
                                      context.mist_config['PASSWORD2'])
        else:
            clear_input_and_send_keys(first_textfield,
                                      context.mist_config['PASSWORD1'])
            clear_input_and_send_keys(second_textfield,
                                      context.mist_config['PASSWORD1'])


def clear_input_and_send_keys(input_field, text):
    end_time = time() + 5
    while time() < end_time:
        while input_field.get_attribute('value') != '':
            input_field.send_keys(u'\ue003')
        if text == '':
            break
        input_field.send_keys(text)
        if input_field.get_attribute('value') != text:
            assert time() + 1 > end_time, "Could not input value %s" % text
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
            And I enter my standard credentials for login
            And I click the sign in button in the landing page popup
        """)
    except NoSuchElementException:
        try:
            context.browser.find_element_by_id("splash")
        except NoSuchElementException:
            raise NoSuchElementException("I am not in the landing page or the"
                                         " home page")
        
    context.execute_steps(u'Then I wait for the mist.io splash page to load')


@given(u'I am logged in to mist.core as {kind}')
def given_logged_in(context, kind):
    if not i_am_in_homepage(context):
        context.execute_steps(u'When I visit mist.core')

    try:
        context.browser.find_element_by_id("top-signup-button")
        if kind == 'rbac_owner':
            context.execute_steps(u"""
                When I open the login popup
                Then I click the email button in the landing page popup
                And I enter my rbac_owner credentials for login
                And I click the sign in button in the landing page popup
            """)
        elif kind == 'rbac_member':
            context.execute_steps(u"""
                When I open the login popup
                Then I click the email button in the landing page popup
                And I enter my rbac_member credentials for login
                And I click the sign in button in the landing page popup
            """)
    except NoSuchElementException:
        try:
            context.browser.find_element_by_id("splash")
        except NoSuchElementException:
            raise NoSuchElementException("I am not in the landing page or the"
                                         " home page")

    context.execute_steps(u'Then I wait for the mist.io splash page to load')


@given(u'I am not logged in to mist.core')
def given_not_logged_in(context):
    if not i_am_in_homepage(context):
        context.execute_steps(u'When I visit mist.core')

    try:
        context.browser.find_element_by_id("splash")
        context.execute_steps(u"""
              Then I wait for the mist.io splash page to load
              And I wait for the links in homepage to appear
              And I logout
        """)
    except NoSuchElementException:
        pass


@then(u'I refresh the browser')
def refresh(context):
    context.browser.refresh()


@then(u'I save the confirmation link and delete the email')
def dispose_registration_email(context):
    context.execute_steps(u"""
            Then I save the confirmation link
            And I delete the confirmation email
    """)


@then(u'I logout')
def logout(context):
    click_the_gravatar(context)
    context.execute_steps(u'''
        Then I wait for 2 seconds
    ''')
    user_menu = context.browser.find_element_by_id('user-menu-popup')

    docs_button = search_for_button(context, 'docs',
                                    user_menu.find_elements_by_class_name('ui-btn'))
    account_button = search_for_button(context, 'account',
                                        user_menu.find_elements_by_class_name('ui-btn'))
    button_to_use = account_button if account_button else docs_button
    ActionChains(context.browser)\
        .move_to_element(button_to_use)\
        .move_by_offset(10, 3 * button_to_use.size['height']/2)\
        .click()\
        .perform()
    try:
        WebDriverWait(context.browser, 10).until(
            EC.element_to_be_clickable((By.ID, "top-signup-button")))
        return
    except TimeoutException:
        raise TimeoutException("Landing page has not appeared after 10 seconds")


@step(u'I follow the link contained in the email sent at "{address}" with '
      u'subject "{subject}"')
def follow_link_inside_email(context, address, subject):
    def get_subject_from_mail(mail):
        text, encoding = decode_header(mail.get('Subject'))[0]
        return text.decode(encoding) if encoding else text

    def filter_contents(mail):
        mail = email.message_from_string(mail)
        return subject == get_subject_from_mail(mail)

    mail = context.mail.user_messages(address, filter_contents)
    assert len(mail) == 1, "User has either more than one or no confirmation " \
                           "email"
    message = email.message_from_string(mail[0]).get_payload()
    str_end = message.find('\n\nIn the meantime')
    if str_end == -1:
        str_end = message.find('\n\nThis request originated')
    link_to_follow = message[(message.find('link:\n\n') + len('link:\n\n')):str_end]
    context.browser.get(link_to_follow)
    sleep(2)


@step(u'I save the confirmation link')
def save_link_inside_email(context):
    def get_subject_from_mail(mail):
        text, encoding = decode_header(mail.get('Subject'))[0]
        return text.decode(encoding) if encoding else text

    def filter_contents(mail):
        mail = email.message_from_string(mail)
        return '[mist.io] Confirm your registration' == get_subject_from_mail(mail)

    mail = context.mail.user_messages(context.mist_config['EMAIL'], filter_contents)
    assert len(mail) == 1, "User has either more than one or no confirmation " \
                           "email"
    message = email.message_from_string(mail[0]).get_payload()
    str_end = message.find('\n\nIn the meantime')
    if str_end == -1:
        str_end = message.find('\n\nThis request originated')
    link_to_follow = message[(message.find('link:\n\n') + len('link:\n\n')):str_end]
    context.mist_config['CONFIRMATION_LINK'] = link_to_follow


@step('I make sure that this link is the same as before at email address'
      ' "{email_address}"')
def check_links_in_confirmation_emails(context, email_address):
    def get_subject_from_mail(mail):
        text, encoding = decode_header(mail.get('Subject'))[0]
        return text.decode(encoding) if encoding else text

    def filter_contents(mail):
        mail = email.message_from_string(mail)
        return '[mist.io] Confirm your registration' == get_subject_from_mail(mail)

    mail = context.mail.user_messages(context.mist_config['EMAIL'], filter_contents)
    assert len(mail) == 1, "User has either more than one or no confirmation " \
                           "email"
    message = email.message_from_string(mail[0]).get_payload()
    str_end = message.find('\n\nIn the meantime')
    if str_end == -1:
        str_end = message.find('\n\nThis request originated')
    link_to_follow = message[(message.find('link:\n\n') + len('link:\n\n')):str_end]
    assert link_to_follow == context.mist_config['CONFIRMATION_LINK'], \
        "Confirmation links %s and %s do not " \
        "match" % (link_to_follow, context.mist_config['CONFIRMATION_LINK'])


@step('I delete the confirmation email')
def delete_confirmation_email(context):
    mailpath = context.mail.path + context.mist_config['EMAIL']
    shutil.rmtree(mailpath)


@when(u'I click the Gravatar')
def click_the_gravatar(context):
    """
    This function tries to click the gravatar button. It has a ridiculous amount
    of code because there is a ridiculous amount of errors happening during
    this simple task. It tries to print the reasons why it didn't work
    """
    msg = ""
    gravatar = context.browser.find_element_by_class_name("gravatar-image")
    focus_on_element(context, gravatar)
    me_button = context.browser.find_element_by_id('me-btn')
    try:
        clicketi_click(context, me_button)
        WebDriverWait(context.browser, int(2)).until(
            EC.visibility_of_element_located((By.ID, 'user-menu-popup-screen')))
        popup_waiting_with_timeout(context, 'user-menu-popup-popup', 'appear', 4)
        return
    except:
        pass
    try:
        clicketi_click(context, gravatar)
        WebDriverWait(context.browser, int(2)).until(
            EC.visibility_of_element_located((By.ID, 'user-menu-popup-screen')))
        popup_waiting_with_timeout(context, 'user-menu-popup-popup', 'appear', 4)
        return
    except:
        pass

    try:
        clicketi_click(context, gravatar)
        try:
            WebDriverWait(context.browser, int(2)).until(
                EC.visibility_of_element_located((By.ID,
                                                  'user-menu-popup-screen')))
            try:
                popup_waiting_with_timeout(context, 'user-menu-popup-popup',
                                           'appear', 4)
                return
            except Exception as e:
                msg = "After clicking the gravatar the grey background " \
                      "appeared but not the popup.(%s)" % type(e)
        except Exception as e:
            msg = "Grey background did not appear after 2 seconds." \
                  "(%s)" % type(e)
    except Exception as e:
        msg = "There was an exception(%s) when trying to click the Gravatar" \
              " image" % type(e)

    try:
        clicketi_click(context, me_button)
        try:
            WebDriverWait(context.browser, int(2)).until(
                EC.visibility_of_element_located((By.ID, 'user-menu-popup-screen')))
            try:
                popup_waiting_with_timeout(context, 'user-menu-popup-popup',
                                           'appear', 4)
                return
            except Exception as e:
                msg += "\nAfter clicking the me-btn the grey background " \
                       "appeared but not the popup.(%s)" % type(e)
        except Exception as e:
            msg += "\nGrey background did not appear after 2 seconds." \
                   "(%s)" % type(e)
    except Exception as e:
        msg += "\nThere was an exception(%s) when trying to click the " \
               "me-btn" % type(e)

    assert False, "I tried clicking the Gravatar but it did not work :(." \
                  "\n%s" % msg


@step(u'there should be a message saying "{error_message}" for error in '
      u'"{type_of_error}"')
def check_error_message(context, error_message, type_of_error):
    assert type_of_error.lower() in ['authentication', 'email', 'password'],\
        "This type of message is not available in the login page"
    if type_of_error == 'email':
        text = safe_get_element_text(context.browser.find_element_by_id('signin-email-error'))
    elif type_of_error == 'password':
        text = safe_get_element_text(context.browser.find_element_by_id('signin-password-error'))
    elif type_of_error == 'authentication':
        text = safe_get_element_text(context.browser.
                                     find_element_by_id('modalLogin').
                                     find_element_by_class_name('error-msg'))
    assert error_message.lower() in text.lower(), "Error message was not %s " \
                                                  "but instead %s" % \
                                                  (error_message, text)

@then(u'I should get an already registered error')
def already_registered(context):
    text = safe_get_element_text(context.browser.find_element_by_id('registerForm').find_elements_by_class_name('center')[0])
    if text != 'Already registered!':
        raise ValueError("Expecting an Already registered! error message and didn't get it")


@then(u'I close the "{object_id}" popup')
def close_popup(context, object_id):
    objectId = 'modal' + object_id
    close_button = context.browser.find_element_by_id(objectId).find_element_by_class_name('modal-close').click()


@then(u'I wait for some reaction for max {seconds} seconds')
def wait_for_some_answer(context, seconds):
    timeout = time() + int(seconds)
    while time() < timeout:
        try:
            context.browser.find_element_by_id("splash")
            return
        except NoSuchElementException:
            pass
        try:
            context.browser.find_element_by_id("signin-email-error")
            return
        except NoSuchElementException:
            pass
        try:
            context.browser.find_element_by_id("signin-password-error")
            return
        except NoSuchElementException:
            pass
        try:
            context.browser.find_element_by_id("signup-email-error")
            return
        except NoSuchElementException:
            pass
        try:
            context.browser.find_element_by_id("signup-password-error")
            return
        except NoSuchElementException:
            pass
        try:
            context.browser.find_element_by_class_name("error-msg")
            return
        except NoSuchElementException:
            pass
        sleep(1)
    assert False, "Nothing has happened in the landing screen after %s seconds"\
                  % seconds


@step(u'I should receive an email at the address "{email_address}" with subject'
      u' "{subject}" within {seconds} seconds')
def check_if_email_arrived_with_delay(context, email_address, subject, seconds):
    timeout = time() + int(seconds)
    while time() < timeout:
        try:
            check_if_email_arrived(context, email_address, subject)
            return True
        except:
            pass
        sleep(1)
    assert False, "Email has not arrived after %s seconds"\
              % seconds


@step(u'I should receive an email at the address "{email_address}" with subject'
      u' "{subject}"')
def check_if_email_arrived(context, email_address, subject):
    if context.mist_config.get(email_address):
        email_address = context.mist_config.get(email_address)
    if context.mist_config.get(subject):
        subject = context.mist_config.get(subject)
    context.execute_steps(u'Then I should receive an email at "%s" with subject'
                          u' "%s"'% (email_address, subject))


@step(u'I follow the link contained in the email sent at the address '
      u'"{email_address}" with subject "{subject}"')
def follow_link_in_email(context, email_address, subject):
    if context.mist_config.get(email_address):
        email_address = context.mist_config.get(email_address)
    if context.mist_config.get(subject):
        subject = context.mist_config.get(subject)
    context.execute_steps(u'Then I follow the link contained in the email sent'
                          u' at "%s" with subject "%s"'
                          % (email_address, subject))


@step(u'I launch a second browser')
def launch_second_browser(context):
    if not context.mist_config.get('browser2'):
        context.mist_config['browser2'] = choose_driver()


@step(u'I quit the second browser')
def quit_second_browser(context):
    switch_active_browser(context)
    context.mist_config['browser2'].quit()
    del context.mist_config['browser2']


@step(u'I switch browser')
def switch_active_browser(context):
    assert context.mist_config.get('browser2'), \
        'There is no second instance of a browser'
    browser2 = context.mist_config['browser2']
    context.mist_config['browser2'] = context.mist_config['browser']
    context.mist_config['browser'] = browser2
    context.browser = context.mist_config['browser']


@step(u'I revoke all api tokens')
def revoke_all_api_tokens(context):
    token_items = context.browser.find_elements_by_class_name('token-record')
    for token_item in token_items:
        revoke_btn = token_item.find_element_by_class_name('ui-btn')
        focus_on_element(context, revoke_btn)
        clicketi_click(context, revoke_btn)
        context.execute_steps(u'''
            Then I expect for "dialog-popup" popup to appear within max 4 seconds
            And I click the button "Yes"
            And I expect for "dialog-popup" popup to disappear within max 4 seconds
        ''')


@step(u'I revoke the api token with name {name}')
def revoke_all_api_tokens(context, name):
    token_items = context.browser.find_elements_by_class_name('token-record')
    for token_item in token_items:
        token_name = token_item.find_element_by_class_name('token-name')
        if name == safe_get_element_text(token_name):
            revoke_btn = token_item.find_element_by_class_name('ui-btn')
            focus_on_element(context, revoke_btn)
            clicketi_click(context, revoke_btn)
            context.execute_steps(u'''
                Then I expect for "dialog-popup" popup to appear within max 4 seconds
                And I click the button "Yes"
                And I expect for "dialog-popup" popup to disappear within max 4 seconds
                ''')


@step(u'I revoke all sessions')
def revoke_all_sessions(context):
    session_items = context.browser.find_elements_by_class_name('session-record')
    for session_item in session_items:
        try:
            revoke_btn = session_item.find_element_by_class_name('ui-btn')
            focus_on_element(context, revoke_btn)
            clicketi_click(context, revoke_btn)
            context.execute_steps(u'''
                Then I expect for "dialog-popup" popup to appear within max 4 seconds
                And I click the button "Yes"
                And I expect for "dialog-popup" popup to disappear within max 4 seconds
                ''')
        except NoSuchElementException:
            pass


@step(u'I should see the landing page within {seconds} seconds')
def wait_for_landing_page(context, seconds):
    try:
        WebDriverWait(context.browser, int(seconds)).until(
            EC.element_to_be_clickable((By.ID, "top-signup-button")))
    except TimeoutException:
        raise TimeoutException("Landing page has not appeared after %s seconds"
                               % seconds)


@step(u'I get the new api token value "{token_name}"')
def get_new_token_value(context, token_name):
    token_text_area = context.browser.find_element_by_id('new-token-value')
    context.mist_config[token_name] = token_text_area.get_attribute('value')


@step(u'I test the api token "{token_value}". It should {work_or_fail}.')
def test_api_token(context, token_value, work_or_fail):
    from mist.core.tests.api.core import MistCoreApi as mist_core
    if work_or_fail not in ['work', 'fail']:
        raise ValueError('Token can either work or fail.')
    response = mist_core(context.mist_config['MIST_URL']).ping(api_token=context.mist_config[token_value]).post()
    if work_or_fail == 'work':
        assert response.status_code == 200, "Api token with value %s did not " \
                                            "work" % context.mist_config[token_value]
    if work_or_fail == 'fail':
        assert response.status_code == 401, "Api token with value %s did not " \
                                            "fail. Returned %s" \
                                            % (context.mist_config[token_value],
                                               response.status_code)


@step(u'I click the button "Never" from the ttl dropdown')
def click_inside_the_ttl_dropdown(context):
    dropbox = context.browser.find_element_by_id('new-token-ttl')
    options = dropbox.find_elements_by_tag_name('option')
    for option in options:
        if 'Never' in safe_get_element_text(option):
            option.click()


@step(u'I visit the url of the machines page')
def visit_machines_url(context):
    machines_url = context.mist_config['MIST_URL']
    if not machines_url.endswith('/'):
        machines_url += '/'
    machines_url += '#/machines'
    context.browser.get(machines_url)
    context.browser.refresh()


@step(u'I should be in the machines page')
def check_if_its_machines_page(context):
    try:
        context.browser.find_element_by_id('machine-list')
        return True
    except NoSuchElementException:
        assert False, ''
