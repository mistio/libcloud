from behave import *
from time import sleep


@then(u'"{text}" graph should be added')
def graph_added(context, text):
    graphs_holder = context.browser.find_element_by_id("graphs")
    sleep(1)
    graphs = graphs_holder.find_elements_by_class_name("ember-view")
    graph_texts = []

    for graph in graphs:
        if text in graph.text:
            return
        graph_texts.append(graph.text)
     #this has to change
    assert False, u'Could not find %s graph in %s' % (text, graph_texts)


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
