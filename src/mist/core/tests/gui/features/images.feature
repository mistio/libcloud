@images
Feature: Actions for Images

  Background:
    Given Test user is added
    Given I am logged in to mist.core
    Given "EC2" backend has been added

  Scenario: Star image from Advanced search
    When I visit the Images page after the counter has loaded
    Then there should be starred Images
    When I search for a "django" Image
    And I click the button "Continue search on server"
    Then Images list should be loaded within 60 seconds