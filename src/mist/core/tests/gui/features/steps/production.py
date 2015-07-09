import imaplib

from behave import *

from time import sleep, time

try:
    from mist.io.tests.settings import TEST_EMAIL, TEST_PASSWORD
except ImportError:
    pass


@given(u'production credentials')
def given_production_creds(context):
    context.production_mail = TEST_EMAIL
    context.production_password = TEST_PASSWORD


@when(u'I visit production')
def visit_production(context):
    context.browser.get("https://mist.io")

@when(u'I click the Sign in button to login')
def click_sign_in(context):
    button = context.browser.find_element_by_id("signin-button")
    button.click()

@when(u'I fill my production credentials')
def fill_prod_creds(context):
    email_textfield = context.browser.find_element_by_id("signin-email")
    password_textfield = context.browser.find_element_by_id("signin-password")

    email_textfield.send_keys(context.production_mail)
    password_textfield.send_keys(context.production_password)


@then(u'I should be logged in to production within {seconds} seconds')
def production_splash(context, seconds):
    end_time = time() + int(seconds)

    while time() < end_time:
        try:
            splash_page = context.browser.find_element_by_id("splash")
            display = splash_page.value_of_css_property("display")
            if 'none' in display:
                return
            sleep(2)
        except:
            sleep(2)

    assert False, u'Splash page is not loaded within %s seconds' % seconds


@when(u'I delete old emails')
def delete_emails(context):
    box = login_email()
    box.select("INBOX")
    typ, data = box.search(None, 'ALL')
    if not data[0].split():
        return

    for num in data[0].split():
        box.store(num, '+FLAGS', '\\Deleted')
    box.expunge()
    logout_email(box)


@then(u'I should receive an email within {seconds} seconds')
def receive_mail(context, seconds):
    end_time = time() + int(seconds)
    error = ""

    while time() < end_time:
        try:
            box = login_email()
            if not box:
                error = "login failed"
                continue
            inbox = box.select("INBOX")
        except Exception as e:
            error = e
            continue

        typ, data = box.search(None, 'ALL')

        if data[0].split():
            return
        else:
            logout_email(box)
            sleep(10)

    assert False, u'Did not receive an email within %s seconds. %s' % (seconds,
                                                                       error)


def login_email():
    box = imaplib.IMAP4_SSL("imap.gmail.com")
    login = box.login(TEST_EMAIL, TEST_PASSWORD)
    if 'OK' in login:
        return box
    else:
        return False


def logout_email(box):
    box.close()
    box.logout()
