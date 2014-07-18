@production
Feature: Production


  Background:
    Given production credentials
    When I visit production

  Scenario: Production testing
    When I click the "SIGN IN" button in the splash page
    And I wait for 3 seconds
    And I fill my production credentials
    And I wait for 2 seconds
    And I click the "Sign in" button inside the "Sign in to your account" popup
    Then I should be logged in to production within 30 seconds
    