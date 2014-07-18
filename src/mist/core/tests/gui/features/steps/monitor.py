from behave import *


@then(u'"{text}" graph should be added')
def graph_added(context, text):
    graphs_holder = context.browser.find_element_by_id("graphs")
    graphs = graphs_holder.find_elements_by_class_name("ember-view")

    for graph in graphs:
        if text in graph.text:
            return

    assert False, u'Could not find %s graph' % text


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

    popup_value = context.browser.find_element_by_class_name("valuePopUp")
    if value == popup_value.text:
        return
    else:
        assert False, u'%s graph has not %s value' % (text, value)
