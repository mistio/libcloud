from behave import *


@then(u'"{text}" graph should be added')
def graph_added(context, text):
    graphs_holder = context.browser.find_element_by_id("graphs")
    graphs = graphs_holder.find_elements_by_class_name("ember-view")

    for graph in graphs:
        if text in graph.text:
            return

    assert False, u'Could not find %s graph' % text