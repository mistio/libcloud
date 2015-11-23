@images
Feature: Actions for Images

  Background:
    Given Test user is added
    Given I am logged in to mist.core
    Given "EC2" backend has been added

  Scenario: Star image from Advanced search
    When I visit the Images page after the counter has loaded
    Then there should be starred Images
    When I search for the "bitnami" Image
    And I click the button "Load more"
    Then Images list should be loaded within 60 seconds
    When I star an Image that contains "bitnami"
    And I clear the Images search bar
    Then Images list should be loaded within 30 seconds