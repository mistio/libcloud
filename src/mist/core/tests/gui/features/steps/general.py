from mist.io.tests.gui.features.steps.general import *
from time import sleep
from selenium.webdriver import ActionChains

try:
    from mist.io.tests.settings import LOCAL
except ImportError:
    LOCAL = True
    pass


@when(u'I visit the splash page')
def visit_splash(context):
    context.browser.get(context.mist_url)


@when(u'I click the "{text}" button in the splash page')
def click_splash_button(context, text):
    buttons = context.browser.find_elements_by_class_name("button")
    for button in buttons:
        if text in button.text:
            button.click()
            return

    assert False, u'Could not find %s button in the splash page' % text


@then(u'I should see a header with title "{text}"')
def see_header_with_title(context, text):
    titles = context.browser.find_elements_by_class_name("ui-title")
    for title in titles:
        if text in title.text:
            return

    assert False, u'Could not find title with text %s in the page' % text


@then(u'I should see a button that contains "{text}"')
def click_button(context, text):
    buttons = context.browser.find_elements_by_class_name("ui-btn")
    for button in buttons:
        if text in button.text:
            return
    buttons = context.browser.find_elements_by_class_name("button")
    for button in buttons:
        if text in button.text:
            return

    assert False, u'Could not find button that contains %s' % text


@when(u'I click the special "{text}" button')
def click_button(context, text):
    button_found = None
    for i in range(0, 10):
        try:
            buttons = context.browser.find_elements_by_class_name("ui-btn")
            for button in buttons:
                # msg += button.text + " : "
                if button.text == text:
                    button_found = button
                    button.click()
                    return
        except:
            if button_found:
                ActionChains(context.browser).move_to_element_with_offset(button_found,0, 20).click().perform()
        sleep(1)

    assert False, u'Could not find %s button' % text
