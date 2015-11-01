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

    if "ui-icon-offline" in classes:
        button.click()
        sleep(1)
        popup = context.browser.find_element_by_id("backend-edit")
        sleep(1)
        slider = popup.find_element_by_class_name("ui-slider-handle")
        sleep(1)
        slider.click()
        sleep(1)
        back_button = popup.find_element_by_class_name("button-back")
        back_button.click()
        sleep(5)