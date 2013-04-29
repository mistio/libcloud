from splinter import Browser
import time
import sys

#pip install splinter #install splinter
#run by ./bin/cloudpy tests.py
#NOTE: if existing_password+existing_email are not valid, THEN EXIT

MIST_URL = 'http://localhost:6543'
existing_email = 'mgogoulos@gmail.com'
existing_password = 'markos'
new_email = 'mgogoulos2@gmail.com'
new_password = 'sasa'
testing_provider = 'Linode' #can also be any value from the backends list
testing_provider_api = '123'
testing_provider_secret = '456'

failed_tests = 0
tests = 0


def main():
    "do the testing"
    browser = Browser()
    try:
        browser.visit(MIST_URL)
    except:
        sys.exit('Check the URL')

    #start the tests
    generic_checks(browser)
    user_checks(browser)
    key_checks(browser)
    backend_checks(browser)
    logout_check(browser)
    show_results(browser)


def show_error(msg):
    "helper function"
    print 'PROBLEM, %s' % msg
    global failed_tests
    failed_tests+=1


def generic_checks(browser):
    global tests
    #ssl site redirect
    tests+=1
    if browser.url != u'https://mist.io/': 
        show_error('did not redirect to https site, ignore when not testing http://mist.io')


def user_checks(browser):
    global tests
    #request signup for existing user
    tests+=1
    browser.find_by_css('#top-signup-button').click()
    browser.fill('email', existing_email)
    browser.find_by_css('#signup-button').click()
    time.sleep(2)
    if not browser.find_by_css('#signup .ajax-error')[0].visible:
        show_error('signup error, should return error for existing user (the check is false if the suplied email does not exist though!)')

    #request signup for new user
    tests+=1
    browser.visit(MIST_URL)
    browser.find_by_css('#top-signup-button').click()
    browser.fill('email', new_email)
    browser.find_by_css('#signup-button').click()
    time.sleep(2)
    if not browser.find_by_css('#success-signup')[0].visible:
        show_error('not showing sign up message for new user')

    #check login has worked
    tests+=1
    browser.visit(MIST_URL)
    browser.find_by_css('#login-header-link').click()
    browser.find_by_css('#login input#email')[0].fill(existing_email)
    browser.find_by_css('#login input#password')[0].fill(existing_password)
    browser.find_by_css('#login .modal-footer input')[0].click()
    time.sleep(2)
    #FIXME in mist.core: input login does not have an id
    if not browser.find_by_css('.logout-placeholder'):
        show_error('Did not login!')
        sys.exit('Exiting')


def key_checks(browser):
    global tests
    #check add key
    tests+=1
    #enter key view
    browser.find_by_css('ul#home-menu li')[2].click()
    existing_keys = len(browser.find_by_css('ul#keys-list li'))
    browser.find_by_css('a#mist-create-key')[0].click()
    browser.find_by_css('#dialog-add-key-popup .ui-input-text input').fill('test key 123')
    browser.find_by_css('#dialog-add-key-popup .ui-btn')[0].click()
    #generate button takes some time
    time.sleep(2)
    browser.find_by_css('#dialog-add-key-popup .ui-btn')[2].click()
    if len(browser.find_by_css('ul#keys-list li')) != existing_keys+1:
        show_error('key not created!')

    key = ''
    for li in browser.find_by_css('ul#keys-list li'):
        if li.find_by_tag('h3')[0].value == 'test key 123':
            key = li
            break
    if key:
        #TEST: check delete key
        tests+=1
        key.click()
        browser.find_by_css('#keys-button-delete').click()
        time.sleep(2)
        browser.find_by_css('#dialog-confirm button')[1].click()
        time.sleep(2)
        browser.visit(MIST_URL)
        browser.find_by_css('ul#home-menu li')[2].click()
        if len(browser.find_by_css('ul#keys-list li')) != existing_keys:
            show_error('key not deleted')
    else:
        show_error('key does not appear on listing!')


def backend_checks(browser):
    global tests
    #TEST: check add backend
    tests+=1
    browser.visit(MIST_URL)
    backends = len(browser.find_by_css('#backend-buttons a'))
    browser.find_by_css('#add-backend-button').click()
    browser.find_by_css('.select-backend-collapsible').click()
    time.sleep(2)
    browser.find_link_by_text(testing_provider).click()
    browser.find_by_css('#create-backend-key')[0].fill(testing_provider_api)
    browser.find_by_css('#create-backend-secret')[0].fill(testing_provider_secret)
    browser.find_by_css('#create-backend-ok')[0].click()
    if len(browser.find_by_css('#backend-buttons a')) != backends+1:
        show_error('backend not added')

    backend = ''
    for a in browser.find_by_css('#backend-buttons a'):
        if a.find_by_tag('span')[1].value == testing_provider:
            backend = a
            break
    if backend:
        #TEST: check delete backend
        tests+=1
        backend.click()
        browser.find_by_css('#backend-delete').click()
        time.sleep(2)
        browser.find_by_css('#backend-delete-confirm button')[0].click()
        if len(browser.find_by_css('#backend-buttons a')) !=backends:
            show_error('backend not deleted')
    else:
        show_error('backend does not appear on listing!')


def logout_check(browser):
    global tests
    #TEST: check logout has worked
    tests+=1
    browser.find_by_css('#me-btn')[0].click()
    browser.find_by_css('.logout-placeholder a')[0].click()
    if browser.driver.get_cookie('beaker.session.id'):
        show_error('Did not logout!')
    

def show_results(browser):
    global tests
    global failed_tests
    time.sleep(2)
    browser.quit()
    if failed_tests:
        print 'Tests run: %s of which %s FAILED' % (tests, failed_tests)
    else:
        print 'Succesfully run %s tests' % tests


if __name__ == "__main__":
    main()


#TESTS TO ADD:
#signup: check email, ensure invitation is receive
#password reset (forgot password)
#add backend /delete
#machines/images received
#create machine
#ssh command with key worked
# destroy machine
