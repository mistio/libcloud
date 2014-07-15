@login
Feature: Login Scenarios

  Background:
    When I visit the splash page

  Scenario: Sign Up success
    When I click the "SIGN IN" button in the splash page
    And I wait for 3 seconds