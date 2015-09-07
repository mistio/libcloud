@production
Feature: Production


  Background:
    When I visit mist.io

  @alert
  Scenario: Production monitor/alert testing
    When I click the "SIGN IN" button in the splash page
    And I wait for 3 seconds
    And I fill my production credentials
    And I click the Sign in button to login
    And I wait for 2 seconds
    Then I wait for the mist.io splash page to load for max 30 seconds

    When I ensure "NephoScale" backend is enabled
    And I wait for 10 seconds
    Then Images counter should be greater than 0 within 80 seconds
    When I click the button "Machines"
    And I wait for 1 seconds
    And I click the button "jenkinsmaster"
    And I wait for 12 seconds

#    Then "Pi" graph should be added
#    And "Pi" graph should have value 3.14

    When I remove previous rules
    And I wait for 1 seconds

    When I delete old emails
    When I focus on the "Add Rule"
    When I click the button "Add Rule"
    And I wait for 3 seconds
    And I click the button "Load"
    And I click the button "pi"
    And I fill "0" as rule value
    And I wait for 2 seconds

    Then I should receive an email within 160 seconds
    When I remove previous rules

  @celery
  Scenario: Celery test with rebooting machine
    Then I wait for the mist.io splash page to load for max 30 seconds
    And I wait for 10 seconds
    Then I logout
    And I wait for 10 seconds
    Then Images counter should be greater than 0 within 80 seconds
    When I click the button "Machines"
    And I choose the "testingmachine" machine
    And I click the button "Actions"
    And I wait for 4 seconds
    And I click the "Reboot" button inside the "Actions" popup
    And I wait for 2 seconds
    And I click the button "Yes"
    And I wait for 2 seconds
    Then "testingmachine" machine state should be "running" within 200 seconds

  @google_sso_registration
  Scenario: Test google authentication registration
    Given That the account with email "tester.mist.io@gmail.com" is deleted
    When I click the "SIGN IN" button in the splash page
    When I click the "Sign in with Google"
    And I wait for 3 seconds
    Then I do the Google login
    Then I logout

  @google_sso_signin
  Scenario: Test google authentication sign in
    When I click the "SIGN IN" button in the splash page
    When I click the "Sign in with Google"
    And I wait for 3 seconds
    Then I do the Google login
    Then I logout

  @github_sso_registration
  Scenario: Test google authentication registration
    Given That the account with email "tester.mist.io@gmail.com" is deleted
    When I click the "SIGN IN" button in the splash page
    When I click the "Sign in with Github"
    And I wait for 3 seconds
    Then I do the Github login
    Then I logout

  @github_sso_signin
  Scenario: Test google authentication sign in
    When I click the "SIGN IN" button in the splash page
    When I click the "Sign in with Github"
    And I wait for 3 seconds
    Then I do the Github login
    Then I logout