@signup
Feature: Login Scenarios

  Scenario: Sign Up success
    When I visit mist.core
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
