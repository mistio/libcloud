@login
Feature: Login Scenarios

  Background:
    When I visit the splash page

  Scenario: Sign Up success
    And I wait for 5 seconds
    When I click the "TRY NOW FOR FREE" button in the splash page
    And I fill in my sign up info
    And I click the "Sign Up" button inside the "Welcome to mist.io!" popup
    Then I should receive an email at "tester@mist.io"
    When I click the link in the email I received
    And I wait for 2 seconds
    And I set the password
    And I click the "OK" button inside the "Password set" popup

  Scenario: Forgot password
    And I wait for 5 seconds
    When I click the "SIGN IN" button
    And I click that I forgot my password
    And I fill in my email for password reset
    And I click the "OK" button inside the "Password reset" popup
    Then I should receive an email at "tester@mist.io"
    When I click the link in the email I received
    And I wait for 2 seconds
    And I reset the password
    And I click the "OK" button inside the "Password reset" popup
