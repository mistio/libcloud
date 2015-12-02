from time import sleep, time
from mist.io.tests.gui.features.steps.machines import *
from mist.io.tests.gui.features.steps.general import *
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException


comparisons = {"==": lambda x,y: x == y,
               ">": lambda x,y: x > y,
               "<": lambda x,y: x < y,
               ">=": lambda x,y: x >= y,
               "<=": lambda x,y: x <= y,
               "!=": lambda x,y: x != y,
               }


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

    if tag_name in safe_get_element_text(machine):
        return
    else:
        assert False, u'%s machine has no %s tag' % (machine_name, tag_name)


@when(u'I fill "{value}" as rule value')
def rule_value(context, value):
    value_input = context.browser.find_element_by_class_name("rule-value")
    value_input.send_keys(u'\ue003')
    value_input.send_keys(value)


@when(u'I focus on the "{name}" button')
def focus_on_add_rule(context, name):
    if context.mist_config.get(name):
        name = context.mist_config[name]
    if "Add Rule" in name:
        button = context.browser.find_element_by_id("add-rule-button")
        position = button.location
        context.browser.execute_script("window.scrollTo(0, %s)" % position['y'])
    elif "Add Graph" in name:
        button = context.browser.find_element_by_id("add-metric-btn")
        position = button.location
        context.browser.execute_script("window.scrollTo(0, %s)" % position['y'])
    return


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
        WebDriverWait(context.browser, 400).until(EC.presence_of_element_located((By.CLASS_NAME, "graph")))
    except TimeoutException:
        raise TimeoutException("No graphs have appeared after 200 seconds")


@when(u'I focus on the "{graph_title}" graph')
def focus_on_a_graph(context, graph_title):
    graphs = context.browser.find_elements_by_class_name('graph')
    graph_title = graph_title.lower()
    for graph in graphs:
        if graph_title in safe_get_element_text(graph.find_element_by_class_name('title')).lower():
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


@step(u'"{graph_title}" graph should be added within {seconds} seconds')
def wait_for_graph_to_appear(context, graph_title, seconds):
    timeout = time() + int(seconds)
    graph_title = graph_title.lower()
    while time() < timeout:
        graphs = context.browser.find_elements_by_class_name('graph')
        for graph in graphs:
            graph = graph.find_element_by_class_name('title')
            graph_text = safe_get_element_text(graph)
            if graph_title in graph_text.lower():
                return
        sleep(1)
    assert False, "Graph with title %s has not appeared after %s seconds"\
                  % (graph_title, seconds)


@then(u'"{graph_title}" graph should have value {operator} {target_value} '
      u'within {seconds} seconds')
def watch_graph_value(context, graph_title, operator, target_value, seconds):
    """
     Clicks the last point of a cpu graph and takes the value of the tooltip container
     and compare it with zero
    """
    if operator not in comparisons.keys():
        raise ValueError("Operator must be one of these: %s" % comparisons.keys())
    graph_title = graph_title.lower()
    graph_to_watch = None
    graphs = context.browser.find_elements_by_class_name('graph')
    for graph in graphs:
        graph_title_text = safe_get_element_text(graph.find_element_by_class_name('title'))
        if graph_title in graph_title_text.lower():
            graph_to_watch = graph
            break
    assert graph_to_watch, "Graph with title %s has not appeared after %s " \
                           "seconds" % (graph_title, seconds)

    timeout = time() + int(seconds)
    target_value = float(target_value)
    while time() < timeout:
        try:
            check_point = graph_to_watch.find_element_by_css_selector(".c3-event-rects .c3-event-rect:nth-last-child(2)")
            check_point.click()
            tooltip = graph_to_watch.find_element_by_css_selector(".c3-tooltip-container td.value")
            tooltip_text = safe_get_element_text(tooltip)
            tooltip_value = tooltip_text.strip()
            if tooltip_value:
                if '%' == tooltip_value[-1]:
                    tooltip_value = tooltip_value[:-1]
                if comparisons[operator](tooltip_value, target_value):
                    return
        except NoSuchElementException:
            pass
        sleep(1)
    assert False, 'Graph did not get a valid value after %s seconds' % seconds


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


@when(u'I remove previous rules')
def remove_previous_rules(context):
    previous_rules = context.browser.find_elements_by_class_name('rule-box')
    rule_length = len(previous_rules)
    if rule_length > 0:
        context.execute_steps(u'Then I expect for buttons inside '
                              u'"basic-condition" to be clickable within max '
                              u'20 seconds')
        position = previous_rules[0].location['y']
        context.browser.execute_script("window.scrollTo(0, %s)" % position)
    while rule_length > 0:
        rule = previous_rules.pop()
        delete_rule_button = rule.find_element_by_class_name('delete-rule-button')
        clicketi_click(context, delete_rule_button)
        previous_rules = context.browser.find_elements_by_class_name('rule-box')
        sleeps = 0
        while len(previous_rules) == rule_length:
            assert sleeps != 10, "Rule hasn't been deleted after 10 seconds"
            sleep(1)
            sleeps += 1
            previous_rules = context.browser.find_elements_by_class_name('rule-box')
        rule_length = len(previous_rules)


@then(u'there should be a gap in the "{graph_title}" graph within {seconds}'
      u' seconds')
def check_for_data_gaps(context, graph_title, seconds):
    graph_title = graph_title.lower()
    graph_to_watch = None
    graphs = context.browser.find_elements_by_class_name('graph')
    for graph in graphs:
        if graph_title in safe_get_element_text(graph.find_element_by_class_name('title')).lower():
            graph_to_watch = graph
            break
    assert graph_to_watch, "Could not find graph with title %s" % graph_title
    timeout = time() + int(seconds)
    gap_found = False
    tooltip = graph_to_watch.find_element_by_css_selector(".c3-tooltip-container")
    import ipdb
    ipdb.set_trace()
    while time() < timeout:
        for i in range(1,10):
            check_point = graph_to_watch.find_element_by_css_selector(".c3-event-rects .c3-event-rect:nth-last-child(%s)" % i)
            check_point.click()
            if not tooltip.is_displayed():
                gap_found = True
                break
        if gap_found:
            break
        sleep(10)
    assert gap_found, "No gap in data after %s seconds" % seconds


@then(u'I delete the "{graph_title}" graph')
def delete_a_graph(context, graph_title):
    graph_title = graph_title.lower()
    graph_to_watch = None
    graphs = context.browser.find_elements_by_class_name('graph')
    for graph in graphs:
        if graph_title in safe_get_element_text(graph.find_element_by_class_name('title')).lower():
            graph_to_watch = graph
            break
    assert graph_to_watch, "Could not find graph with title %s" % graph_title
    try:
        x_button = graph_to_watch.find_element_by_class_name('icon-xx')
    except NoSuchElementException:
        assert False, "Could not find X button in the graph with title %s" % graph_title
    x_button.click()
    context.execute_steps(u'''
        Then I expect for "dialog-popup" popup to appear within max 10 seconds
        When I click the "Yes" button inside the "Remove Graph" popup
    ''')
    timeout = time() + 20
    while time() < timeout:
        try:
            graph_to_watch.is_displayed()
        except Exception:
            return
    assert False, "Graph %s has not disappeared after 20 seconds" % graph_title


@then(u'I wait until {name} machine from {provider} provider to disappeared within {seconds} seconds')
def check_machine_deletion(context, name, provider, seconds):
    if provider == "EC2":
        context.execute_steps(u'Then %s machine state should be "terminated" within %s seconds' %(name,seconds) )

    else:
        machines_elements = context.browser.find_elements_by_css_selector('#machine-list-container li .machine-name')
        #list with machine's names
        machines_names_list = [safe_get_element_text(machine_element) for machine_element in machines_elements]
        end_time = time() + int(seconds)
        while time() < end_time:
            if name not in machines_names_list:
                break


@then(u'I test the ssh connection and I check if my script succeeded')
def check_my_script(context):
    """
    This step will press the shell button and wait for the connection to be
    established and then will try to execute a command in the server and
    check if the script touch ~/kati succeeded by compare the file modification time.
    """
    end_time = time() + 10
    terminal = None
    while time() < end_time:
        try:
            terminal = context.browser.find_elements_by_class_name('terminal')
            if len(terminal) > 0:
                terminal = terminal[0]
                break
            sleep(1)
        except NoSuchElementException:
            sleep(1)
    assert terminal, "Terminal has not opened 10 seconds after pressing the " \
                     "button. Aborting!"

    connection_max_time = time() + 200
    lines = []

    # waiting for "Connecting bla bla bla" to be written
    while time() < connection_max_time:
        update_lines(terminal, lines)
        print(lines)
        if len(lines) > 0:
            assert re.match("Connecting\sto\s([0-9]{1,3}\.){4}\.\.", lines[0]),\
                "Shell is not connecting to server"
            break
        assert time() + 1 < connection_max_time, "Shell hasn't connected after"\
                                                 "60 seconds. Aborting!"
        sleep(1)

    # waiting for command input to become available
    while time() < connection_max_time:
        update_lines(terminal, lines)
        print(lines)
        if re.search(":~\$", lines[-1]):
            break
        assert time() + 1 < connection_max_time, "Error while connecting"
        sleep(1)

    expected_command_output = len(lines)
    terminal.send_keys("stat kati\n")
    command_end_time = time() + 20

    # check the modify time
    while time() < command_end_time:
        update_lines(terminal, lines)
        if len(lines) > expected_command_output and re.search(":~\$", lines[-1]):
            my_list=[]
            #search for modify time
            for i in range(0,len(lines)):
                if re.search("Modify", lines[i]):
                    modify_text =lines[i]
                    modify_text_t = modify_text.rstrip().lstrip()
                    my_list = modify_text_t.split()
                    break
            break

    expected_command_output_second = len(lines)
    terminal.send_keys('date +"%T"\n')

    # check the time now
    while time() < command_end_time:
        update_lines(terminal, lines)
        if len(lines) > expected_command_output_second and re.search(":~\$", lines[-1]):
            #search for time now
            for i in range(0,len(lines)):
                if re.search("^(([0-1]?[0-9])|([2][0-3])):([0-5]?[0-9])(:([0-5]?[0-9]))?$",lines[i]):
                    time_text = lines[i]
                    time_text_t = time_text.rstrip().lstrip()
                    #compare modify time and time now
                    if my_list[2] < time_text_t:
                        context.browser.find_element_by_id('shell-back').click()
                        return
    assert False, "Command output took too long"