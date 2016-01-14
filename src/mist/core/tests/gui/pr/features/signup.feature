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