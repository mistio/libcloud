@login
Feature: Login Scenarios

  Background:
    When I visit mist.core

  @login-logout
  Scenario: Try to login and logout
    When I open the login popup
    Then I click the email button in the landing page popup
    And I enter my login credentials
    And I click the sign in button in the landing page popup
    And I wait for the mist.io splash page to load
    Then I wait for 2 seconds
    And I logout

  @signup
  Scenario: Sign Up success
    When I open the signup popup
    Then I click the email button in the landing page popup
    And I enter my signup credentials
    And I wait for 2 seconds

#  @forgot-password
#  Scenario: Forgot password
#    When I click the "SIGN IN" button in the splash page
#    And I click that I forgot my password
#    And I wait for 1 seconds
#    And I fill in my email for password reset
#    And I click the "OK" button inside the "Password reset" popup
#    And I wait for 2 seconds
#    Then I should receive an email at "tester@mist.io"
#    When I wait for 2 seconds
#    When I click the link in the email I received
#    And I wait for 2 seconds
#    And I reset the password
#    And I click the "OK" button inside the "Password reset" popup
