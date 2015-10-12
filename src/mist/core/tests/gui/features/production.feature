@production
Feature: Production

  @alert
  Scenario: Production monitor/alert testing
    Given I am logged in to mist.core
    Then I wait for the links in homepage to appear
    When I ensure "NephoScale" backend is enabled
    When I visit the Machines page after the counter has loaded
    And I click the button "jenkinsmaster"
    And I wait for 12 seconds

#    Then "Pi" graph should be added
#    And "Pi" graph should have value 3.14

    When I remove previous rules
    And I wait for 1 seconds

    When I delete old emails
    When I focus on the "Add Rule" button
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
    Given I am logged in to mist.core
    Then I wait for the links in homepage to appear
    When I visit the Machines page after the counter has loaded
    And I choose the "testingmachine" machine
    And I click the button "Actions"
    And I wait for 4 seconds
    And I click the "Reboot" button inside the "Actions" popup
    And I wait for 2 seconds
    And I click the button "Yes"
    And I wait for 2 seconds
    Then "testingmachine" machine state should be "running" within 200 seconds

  @google_sso_signin
  Scenario: Test google authentication sign in
    Given I am not logged in to mist.core
    When I click the "SIGN IN" button in the splash page
    And I wait for 1 seconds
    When I click the button "Sign in with Google"
    And I wait for 3 seconds
    Then I do the Google login
    Then I logout

  @github_sso_signin
  Scenario: Test google authentication sign in
    Given I am not logged in to mist.core
    When I click the "SIGN IN" button in the splash page
    And I wait for 1 seconds
    When I click the button "Sign in with Github"
    And I wait for 3 seconds
    Then I do the Github login
    Then I logout

  @google_sso_registration
  Scenario: Test google authentication registration
    Given I am not logged in to mist.core
    Given That the account with email "register.mist.io@gmail.com" is deleted
    Given special Google account for registration testing
    When I click the "SIGN IN" button in the splash page
    When I click the button "Sign in with Google"
    And I wait for 3 seconds
    Then I do the Google login
    Then my name should be "Register Bot"
    Then I visit the Account page
    Then I wait for the mist.io splash page to load
    When I click the button "Account Details"
    And I wait for 3 seconds
    Then I should read "Register" in input with id "details-first-name"
    And I should read "Bot" in input with id "details-last-name"
    Then I logout

  @github_sso_registration
  Scenario: Test google authentication registration
    Given I am not logged in to mist.core
    Given That the account with email "register.mist.io@gmail.com" is deleted
    Given special Github account for registration testing
    When I click the "SIGN IN" button in the splash page
    When I click the button "Sign in with Github"
    And I wait for 3 seconds
    Then I do the Github login
    Then my name should be "Register Bot"
    Then I visit the Account page
    Then I wait for the mist.io splash page to load
    And I should read "Register" in input with id "details-first-name"
    And I should read "Bot" in input with id "details-last-name"
    Then I logout
