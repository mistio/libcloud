from mist.core.tests.gui.steps.user_actions import *
from mist.io.tests.gui.features.steps.general import *

import random
import string

@then(u'I give a random team name for {action} team')
def give_random_team_name(context, action):
    random_team_name = ''.join([random.choice(string.ascii_letters +
                                                string.digits) for _ in
                                  range(6)])
    if action == 'new':
        team_input = context.browser.find_element_by_id("team-name")
    elif action == 'edit':
        team_input = context.browser.find_element_by_id("team-edit-new-name")
    else:
        raise ValueError("Action can be either new or edit.")
    context.mist_config['random_team_name'] = random_team_name
    clear_input_and_send_keys(team_input, random_team_name)


@then(u'I search for the random team name i gave before')
def search_team(context):
    if context.mist_config.get('random_team_name'):
        text = context.mist_config.get('random_team_name')
    input_field = context.browser.find_element_by_class_name('team-search')
    while input_field.get_attribute('value') != '':
        input_field.send_keys(u'\ue003')
    search_for_something(context, text, 'team')


@then(u'I should see the team added within {seconds}' u'seconds')
def assert_machine_added(context, seconds):
    if context.mist_config.get('random_team_name'):
        name = context.mist_config.get('random_team_name')

    end_time = time() + int(seconds)
    while time() < end_time:
        team = get_team(context, name)
        if team:
            return
        sleep(2)

    assert False, u'%s is not added' % name


@step(u'I clear the search bar')
def clear_search_bar(context):
    input_field = context.browser.find_element_by_class_name('team-search')
    while input_field.get_attribute('value') != '':
        input_field.send_keys(u'\ue003')

@then(u'the random team should be deleted')
def random_team_deleted(context):
    if context.mist_config.get('random_team_name'):
        name = context.mist_config.get('random_team_name')

    teams = context.browser.find_elements_by_css_selector(".ui-listview li")
    for team in teams:
        if name in safe_get_element_text(team):
            assert False, u'%s Team is not deleted'


@then(u'I choose the randomly created team')
def choose_random_team(context):
    if context.mist_config.get('random_team_name'):
        name = context.mist_config.get('random_team_name')   

    end_time = time() + 20
    while time() < end_time:
        team = get_team(context, name)
        if team:
            checkbox = team.find_element_by_class_name("ui-checkbox")
            checkbox.click()
            return

        sleep(2)
    assert False, u'Could not choose/tick %s machine' % name


def get_team(context, name):
    try:
        placeholder = context.browser.find_element_by_id("team-list-page")
        teams = placeholder.find_elements_by_tag_name("li")

        for team in teams:
            team_text = safe_get_element_text(team)
            if name in team_text:
                return team

        return None
    except NoSuchElementException:
        return None
    except StaleElementReferenceException:
        return None
