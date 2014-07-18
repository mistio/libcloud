from mist.io.tests.gui.features.steps.general import *

from time import time, sleep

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