from time import sleep
from mist.io.tests.gui.features.steps.backends import *
from mist.io.tests.gui.features.steps.general import *


@when(u'I ensure "{title}" backend is enabled')
def ensure_backend_enabled(context, title):
    flag = False
    backends = context.browser.find_element_by_id("backend-buttons")
    backend_buttons = backends.find_elements_by_class_name("ui-btn")

    for button in backend_buttons:
        button_text = safe_get_element_text(button)
        if title.lower() == button_text.lower():
            flag = True
            break

    assert flag, "Backend %s has not been added" % title
    icon = button.find_element_by_class_name("ui-btn-icon-left")
    classes = icon.get_attribute("class")

    if "offline" in classes:
        button.click()
        sleep(1)
        popup = context.browser.find_element_by_id("backend-edit")
        sleep(1)
        slider = popup.find_element_by_class_name("ui-slider-handle")
        sleep(1)
        slider.click()
        sleep(1)
        back_button = popup.find_element_by_class_name("close")
        back_button.click()
        sleep(5)


@when(u'I check if the "{name}" provider is already added')
def check_the_provider_exist(context, name):
    backends = context.browser.find_element_by_id("backend-buttons")
    backend_buttons = backends.find_elements_by_class_name("ui-btn")

    for button in backend_buttons:
        button_text = safe_get_element_text(button)
        if name.lower() == button_text.lower():
            context.execute_steps(u' When I ensure "%s" backend is enabled' %name)
            break

    else:
        provider_name = name
        provider_upper = provider_name.upper()
        context.execute_steps(u'''
        Then I expect for "add-backend" to be clickable within max 10 seconds
        When I click the button "Add cloud"
        Then I expect for "new-backend-provider" panel to appear within max 2 seconds
        And I click the button "%s"
        And I expect for "new-backend-provider" panel to disappear within max 2 seconds
        Then I expect for "backend-add-fields" to be visible within max 2 seconds
        When I use my "%s" credentials
        And I click the button "Add"
        Then the "%s" backend should be added within 60 seconds
        ''' % (name, provider_upper, name))


@step(u'I check the "{boolean}" and decide to delete or not the "{name}" provider')
def decide_what_to_do_with_the_provider(context, boolean, name):
     backends = context.browser.find_element_by_id("backend-buttons")
     backend_buttons = backends.find_elements_by_class_name("ui-btn")
     for button in backend_buttons:
         button_text = safe_get_element_text(button)
         if name.lower() == button_text.lower() and boolean == 'true':
             context.execute_steps(u"""
             When I click the button "%s"
             Then I expect for "backend-edit-popup" popup to appear within max 4 seconds
             Then I expect for buttons inside "backend-edit-popup" to be clickable within max 8 seconds
             And I click the button "DELETE"
             And I click the button "YES"
             And I expect for "backend-edit-popup" popup to disappear within max 4 seconds
             """ %(name))
             break
