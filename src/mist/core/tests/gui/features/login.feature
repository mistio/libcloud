@login
Feature: Login Scenarios

  Background:
    When I visit mist.core

  @signup
  Scenario: Sign Up success
    Given There is no user in the db with email "pr.tester.mist.io@gmail"
    When I open the signup popup
    Then I click the email button in the landing page popup
    And I enter my signup credentials
    And I click the sign up button in the landing page popup
    Then I should receive an email at "pr.tester.mist.io@gmail" with subject "[mist.io] Confirm your registration"
    And I follow the link contained in the email sent at "pr.tester.mist.io@gmail" with subject "[mist.io] Confirm your registration"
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

  @forgot-password
  Scenario: Forgot password
    When I open the login popup
    Then I click the email button in the landing page popup
    And I click the forgot password button in the landing page popup
    And I enter my pass_reset_email credentials
    And I click the reset_password_email_submit button in the landing page popup
    Then I should receive an email at "pr.tester.mist.io@gmail" with subject "[mist.io] Password reset request"
    And I follow the link contained in the email sent at "pr.tester.mist.io@gmail" with subject "[mist.io] Password reset request"
    And I enter my pass_reset credentials
    Then I click the reset_pass_submit button in the landing page popup
    And I wait for the mist.io splash page to load
    And I logout
