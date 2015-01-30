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

    assert False, u'Could not find %s graph in %s' % (text, graph_texts)


@then(u'"{text}" graph should have value {value}')
def graph_has_value(context, text, value):
    graphs_holder = context.browser.find_element_by_id("graphs")
    graphs = graphs_holder.find_elements_by_class_name("ember-view")

    for graph in graphs:
        if text in graph.text:
            break

    graph.click()
    sleep(1)
    svg = graph.find_element_by_tag_name("svg")
    svg.click()
    sleep(1)
    pi = context.browser.find_elements_by_id('graph-dt_jenkinsmastermist_python_pi').find_elements_by_class_name("graphValue")

    if value not in pi.text:
        assert False, u'%s graph has not %s value' % (text, value)
