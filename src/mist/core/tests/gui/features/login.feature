@login
Feature: Login Scenarios

  Background:
    When I visit the splash page

  Scenario: Sign Up success
    When I click the "TRY NOW FOR FREE" button in the splash page
    And I fill in my sign up info
    And I click the "Sign Up" button inside the "Welcome to mist.io!" popup
    Then I should receive an email at "tester@mist.io"
