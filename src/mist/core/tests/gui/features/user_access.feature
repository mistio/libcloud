@user-access
Feature: Login Scenarios

  Background:
    When I visit mist.core

  @signup
  Scenario: Sign Up success
    Given I am not logged in to mist.core
    Given there is no user in the db with email "EMAIL"
    When I open the signup popup
    Then I click the email button in the landing page popup
    And I enter my signup credentials
    And I click the sign up button in the landing page popup
    Then I should receive an email at the address "EMAIL" with subject "[mist.io] Confirm your registration"
    And I follow the link contained in the email sent at the address "EMAIL" with subject "[mist.io] Confirm your registration"
    Then I enter my password_setting credentials
    And I click the submit button in the landing page popup
    And I wait for the mist.io splash page to load
    Then I logout

  @login-logout
  Scenario: Try to login and logout
    When I open the login popup
    Then I click the email button in the landing page popup
    And I enter my login credentials
    And I click the sign in button in the landing page popup
    And I wait for the mist.io splash page to load
    And I logout

  @multiple-login
  Scenario: Launch two browsers and try to login from both
    Given Test user is added
    When I visit mist.core
    Given I am logged in to mist.core
    When I launch a second browser
    And I switch browser
    When I visit mist.core
    Given I am logged in to mist.core
    When I visit the Account page
    Then I wait for the mist.io splash page to load
    When I focus on the "Create Token" button
    And I revoke all sessions
    Then I wait for 2 seconds
    When I switch browser
    And I refresh the current page
    Then I should see the landing page within 10 seconds
    Then I switch browser
    When I focus on the "Home" button
    Then I logout
    And I quit the second browser

  @api-token-test
  Scenario: Create and delete api tokens
    Given Test user is added
    When I visit mist.core
    Given I am logged in to mist.core
    When I visit the Account page
    Then I wait for the mist.io splash page to load
    When I focus on the "Create Token" button
    And I revoke all api tokens
    Then I click the button "Create Token"
    And I expect for "token-popup-popup" popup to appear within max 4 seconds
    Then I type "blabla" in input with id "new-token-name"
    When I click the button "Select"
    And I wait for 1 seconds
    Then I click the button "Never" from the ttl dropdown
    When I click the "Create Token" button inside the "Create Token" popup
    And I wait for 1 seconds
    Then I type "PASSWORD1" in input with id "token-password"
    And I wait for 1 seconds
    When I click the "Submit Password" button inside the "Verify Your Password" popup
    And I wait for 1 seconds
    When I get the new api token value "BLABLA_TOKEN"
    Then I test the api token "BLABLA_TOKEN". It should work.
    When I click the "_x_" button inside the "Token blabla Created" popup
    And I revoke the api token with name blabla
    Then I test the api token "BLABLA_TOKEN". It should fail.
    And I logout

  @forgot-password
  Scenario: Forgot password
    When I open the login popup
    Then I click the email button in the landing page popup
    And I click the forgot password button in the landing page popup
    And I enter my pass_reset_email credentials
    And I click the reset_password_email_submit button in the landing page popup
    Then I should receive an email at the address "EMAIL" with subject "[mist.io] Password reset request"
    And I follow the link contained in the email sent at the address "EMAIL" with subject "[mist.io] Password reset request"
    And I enter my pass_reset credentials
    Then I click the reset_pass_submit button in the landing page popup
    And I wait for the mist.io splash page to load
    And I logout

  @check-error-messages
  Scenario: Make sure that the error messages appear
    When I open the login popup
    Then I click the email button in the landing page popup
    And I enter my login credentials
    And I click the sign in button in the landing page popup
    Then I wait for some reaction for max 3 seconds
    Then there should be a message saying "Authentication failed!" for error in "authentication"
    Then I close the login popup
    And I wait for 1 seconds

    When I open the login popup
    Then I click the email button in the landing page popup
    And I enter my invalid_email credentials
    And I click the sign in button in the landing page popup
    Then I wait for some reaction for max 3 seconds
    Then there should be a message saying "Please enter a valid email" for error in "email"
    Then I close the login popup
    And I wait for 1 seconds

    When I open the login popup
    Then I click the email button in the landing page popup
    And I enter my no_password credentials
    And I click the sign in button in the landing page popup
    Then I wait for some reaction for max 3 seconds
    Then there should be a message saying "Please enter your password" for error in "password"
    Then I close the login popup
    And I wait for 1 seconds
