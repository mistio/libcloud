@images
Feature: Actions for Images

  Background:
    Given backends credentials
    Given Test user is added
    Given I am logged in to mist.io
    When I visit mist.io
    Given "EC2 AP NORTHEAST" backend added

  Scenario: Star image from Advanced search
    When I click the button that contains "Images"
    Then Images list should be loaded within 30 seconds
    And there should be starred Images
    When I search for a "django" Image
    And I click the button that contains "Continue search on server"
    Then Images list should be loaded within 60 seconds