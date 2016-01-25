@signup
Feature: Login Scenarios

  Scenario: Sign Up success
    When I visit mist.core
    Given I am not logged in to mist.core
    When I open the signup popup
    Then I click the email button in the landing page popup
    And I enter my standard credentials for signup
    And I click the sign up button in the landing page popup
    Then I should receive an email at the address "EMAIL" with subject "[mist.io] Confirm your registration"
    And I follow the link contained in the email sent at the address "EMAIL" with subject "[mist.io] Confirm your registration"
    Then I enter my alt credentials for signup_password_set
    And I click the submit button in the landing page popup
    And I wait for the mist.io splash page to load
    Then I logout

  @login-logout
  Scenario: Try to login and logout
    When I visit mist.core
    When I open the login popup
    Then I click the email button in the landing page popup
    And I enter my alt credentials for login
    And I click the sign in button in the landing page popup
    And I wait for the mist.io splash page to load
    And I logout

  @forgot-password
  Scenario: Forgot password
    When I open the login popup
    Then I click the email button in the landing page popup
    And I click the forgot password button in the landing page popup
    And I enter my standard credentials for password_reset_request
    And I click the reset_password_email_submit button in the landing page popup
    Then I should receive an email at the address "EMAIL" with subject "[mist.io] Password reset request"
    And I follow the link contained in the email sent at the address "EMAIL" with subject "[mist.io] Password reset request"
    And I enter my standard credentials for password_reset
    Then I click the reset_pass_submit button in the landing page popup
    And I wait for the mist.io splash page to load
    And I logout

  @check-redirect
  Scenario: Add EC2 cloud, go to Machines logout and check redirect
    Given I am logged in to mist.core
    Given "EC2" cloud has been added
    Then I logout
    And I visit the url of the machines page
    When I wait for 2 seconds
    Then I click the email button in the landing page popup
    When I enter my standard credentials for login
    And I click the sign in button in the landing page popup
    Then I wait for the mist.io splash page to load
    And I should be in the machines page
    Then I logout