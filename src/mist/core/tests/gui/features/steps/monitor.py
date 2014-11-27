from behave import *


@then(u'"{text}" graph should be added')
def graph_added(context, text):
    graphs_holder = context.browser.find_element_by_id("graphs")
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

    svg = graph.find_element_by_tag_name("svg")
    svg.click()

    popups = context.browser.find_elements_by_class_name("valuePopUp")

    for popup in popups:
        if value == popup.text:
            return
    assert False, u'%s graph has not %s value' % (text, value)
