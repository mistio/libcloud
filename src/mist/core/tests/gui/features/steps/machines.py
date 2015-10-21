from time import sleep, time
from mist.io.tests.gui.features.steps.machines import *
from mist.io.tests.gui.features.steps.general import *
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException


@when(u'I remove previous tags')
def remove_previous_tags(context):
    tags_popup = context.browser.find_element_by_id("machine-tags-popup")
    tags_list = tags_popup.find_element_by_class_name("ui-listview")

    tags = tags_list.find_elements_by_tag_name("button")

    if tags:
        for tag in tags:
            tag.click()
            sleep(10)
    return


@when(u'I fill in the "{text}" tag name')
def fill_tag_name(context, text):
    tags_popup = context.browser.find_element_by_id("machine-tags-popup")
    tag_field = tags_popup.find_element_by_tag_name("input")

    tag_field.send_keys(text)
    return


@then(u'"{machine_name}" should have the "{tag_name}" tag')
def assert_tag_added(context, machine_name, tag_name):
    machine = get_machine(context, machine_name)

    if tag_name in machine.text:
        return
    else:
        assert False, u'%s machine has no %s tag' % (machine_name, tag_name)


@when(u'I remove previous rules')
def remove_previous_rules(context):
    while True:
        rules = context.browser.find_elements_by_class_name("delete-rule-button")

        if rules:
            rule = rules[0]
            position = rule.location
            context.browser.execute_script("window.scrollTo(0, %s)" % position['y'])
            rule.click()
            sleep(5)
        else:
            break

    return


@when(u'I fill "{value}" as rule value')
def rule_value(context, value):
    value_input = context.browser.find_element_by_class_name("rule-value")
    value_input.send_keys(u'\ue003')
    value_input.send_keys(value)


@when(u'I focus on the "{name}" button')
def focus_on_add_rule(context, name):
    if "Add Rule" in name:
        button = context.browser.find_element_by_id("add-rule-button")
        position = button.location
        context.browser.execute_script("window.scrollTo(0, %s)" % position['y'])
    elif "Add Graph" in name:
        button = context.browser.find_element_by_id("add-metric-btn")
        position = button.location
        context.browser.execute_script("window.scrollTo(0, %s)" % position['y'])
    return


<<<<<<< HEAD
@when(u'I click the "{text}" button inside the "{popup_title}" specific popup')
def click_button_within_graph_popup(context, text, popup_title):
    buttons_holder = context.browser.find_element_by_id("metric-add-popup")
    sleep(1)
    graphs_buttons = buttons_holder.find_elements_by_class_name("ember-view")

    for graph in graphs_buttons:
        if text in graph.text:
            found_graph = graph
            break
    #assert False, u' Popup with title %s cannot be found' % popup_title
    buttons = found_graph.find_elements_by_class_name("ui-btn")
    click_button_from_collection(context, text, buttons,
                                 error_message='Could not find %s button'
                                               ' inside %s popup' %
                                               (text, popup_title))


@step(u"I enable monitoring if it's not enabled")
def enable_monitoring(context):
    try:
        button = context.browser.find_element_by_id("enable-monitoring-btn")
        clicketi_click(context, button)
        try:
            dialog = WebDriverWait(context.browser, 4).until(EC.visibility_of_element_located((By.ID, "dialog")))
            button_collection = dialog.find_elements_by_class_name('ui-btn')
            click_button_from_collection(context, "yes", button_collection)
        except TimeoutException:
            raise TimeoutException("Dialog for enabling deployment did not "
                                   "appear after 4 seconds")
    except NoSuchElementException:
        pass


@step(u'I wait for the graphs to appear')
def wait_graphs_to_appear(context):
    try:
        WebDriverWait(context.browser, 200).until(EC.presence_of_element_located((By.CLASS_NAME, "graph")))
    except TimeoutException:
        raise TimeoutException("No graphs have appeared after 200 seconds")


@when(u'I focus on the "{graph_title}" graph')
def focus_on_a_graph(context, graph_title):
    graphs = context.browser.find_elements_by_class_name('graph')
    graph_title = graph_title.lower()
    for graph in graphs:
        if graph_title in graph.find_element_by_class_name('title').text.lower():
            position = graph.location['y']
            context.browser.execute_script("window.scrollTo(0, %s)" % position)
            return
    assert False, "Could not find graph with title %s" % graph_title


@step(u'I expect the metric buttons to appear within {seconds} seconds')
def wait_metric_buttons(context, seconds):
    metrics_popup = context.browser.find_element_by_id('metric-add-popup')
    timeout = time() + int(seconds)
    while time() < timeout:
        try:
            metrics_popup.find_element_by_class_name('nest')
            return
        except NoSuchElementException:
            sleep(1)
    assert False, "Metric buttons inside popup did not appear after %s " \
                  "seconds" % seconds


@step(u'Then "{graph_title}" graph should be added within {seconds} seconds')
def wait_for_graph_to_appear(context, graph_title, seconds):
    timeout = time() + int(seconds)
    graph_title = graph_title.lower()
    while time() < timeout:
        graphs = context.browser.find_elements_by_class_name('graph')
        for graph in graphs:
            if graph_title in graph.find_element_by_class_name('title').text.lower():
                return
        sleep(1)
    assert False, "Graph with title %s has not appeared after %s seconds"\
                  % (graph_title, seconds)


@then(u'"{text}" graph should have value {value}')
def graph_has_value(context, text, value):
    graphs_holder = context.browser.find_element_by_id("graphs")
    graphs = graphs_holder.find_elements_by_class_name("graphValue")

    for graph in graphs:
        if value in graph.text:
            return

    pi = context.browser.find_elements_by_id('graph-dt_jenkinsmastermist_python_pi')

    if value not in pi.text:
        assert False, u'%s graph has not %s value' % (text, value)


@then(u'default cpu graph should have value greater than zero')
def graph_cpu_greater_than_zero(context):
    """
     Clicks the last point of a cpu graph and takes the value of the tooltip container
     and compare it with zero

    """
    cpu = context.browser.find_element_by_id("graph-dt_i_e436ed41cpu_total_nonidle-0")

    check_point = cpu.find_element_by_css_selector("rect.c3-event-rect:nth-last-child(1)")

    #click on the checkpoint
    check_point.click()

    #get the tooltip text and convert it to float without the symbol
    tooltip_actual = cpu.find_element_by_css_selector("div.c3-tooltip-container td.value")
    tooltip_actual_text = tooltip_actual.text
    tooltip_actual_text = float(tooltip_actual_text[:-1])
    if tooltip_actual_text > 0.0:
        return

    assert False, u'Graph metrics did not appear'


@when(u'I give a "{name}" name for my custom metric')
def fill_metric_mame(context,name):
    textfield = context.browser.find_element_by_id("custom-plugin-name")
    my_metric_name = name
    for letter in my_metric_name:
        textfield.send_keys(letter)


@when(u'I give a default script for python script')
def fill_default_script(context):
    textfield = context.browser.find_element_by_id("custom-plugin-script")
    textfield.clear()
    my_script ="import time\n\ntry:\n    from urllib2 import urlopen \n\n" \
               "except ImportError:\n    from urllib import urlopen\n" \
               "URL = 'https://mist.io'\n\n" \
               "TEXT = 'GOVERN YOUR CLOUDS'\nCHECK_TIMES = 10\nRESULT = -1\n\n" \
               "def read():\n    global CHECK_TIMES\n    global RESULT\n" \
               "    if CHECK_TIMES < 10:\n        CHECK_TIMES += 1\n        return RESULT\n" \
               "    CHECK_TIMES = 0\n\n    start=time.time()\n    try:\n" \
               "        nf=urlopen(URL)\n    except:\n        RESULT = -1\n" \
               "        return RESULT\n    page=nf.read()\n    end=time.time()\n" \
               "    nf.close()\n    if TEXT in page:\n        RESULT = end - start\n" \
               "    else:\n        RESULT =  -1\n    return RESULT"
    for letter in my_script:
        textfield.send_keys(letter)
