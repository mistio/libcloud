import imaplib
import requests

from behave import *

from time import sleep, time

try:
    from mist.io.tests.settings import TEST_EMAIL, TEST_PASSWORD
except ImportError:
    pass


@when(u'I click the Sign in button to login')
def click_sign_in(context):
    button = context.browser.find_element_by_id("signin-button")
    button.click()


@when(u'I fill my production credentials')
def fill_prod_creds(context):
    email_textfield = context.browser.find_element_by_id("signin-email")
    password_textfield = context.browser.find_element_by_id("signin-password")

    email_textfield.send_keys(context.mist_config['EMAIL'])
    password_textfield.send_keys(context.mist_config['PASSWORD1'])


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


@given(u'That the account with email "{email}" is deleted')
def delete_email_acount(context, email):
    # requests.packages.urllib3.disable_warnings()
    payload = {'password': context.mist_config['PASSWORD1']}
    url = "{0}/{1}/{2}".format(context.mist_config['MIST_URL'], 'delete_account'
                               , email)
    response = requests.post(url, data=payload)
    if response.status_code != 200:
        raise requests.RequestException

