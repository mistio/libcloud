@production
Feature: Production


  Background:
    Given production credentials
    When I visit production

  @alert
  Scenario: Production monitor/alert testing
    When I click the "SIGN IN" button in the splash page
    And I wait for 3 seconds
    And I fill my production credentials
    And I wait for 2 seconds
    And I click the "Sign in" button inside the "Sign in to your account" popup
    Then I should be logged in to production within 30 seconds

    When I ensure "NephoScale" backend is enabled
    And I wait for 10 seconds
    Then Images counter should be greater than 0 within 80 seconds
    When I click the button that contains "Machines"
    And I wait for 1 seconds
    And I click the button that contains "jenkinsmaster"
    And I wait for 12 seconds

#    Then "Pi" graph should be added
#    And "Pi" graph should have value 3.14

    When I remove previous rules
    And I wait for 1 seconds

    When I focus on the "Add Rule" button
    When I click the button that contains "Add Rule"
    And I wait for 3 seconds
    And I click the button that contains "Load"
    And I click the button that contains "Pi"
    And I fill "0" as rule value
    And I wait for 2 seconds

    When I delete old emails
    Then I should receive an email within 160 seconds
    When I remove previous rules

  @celery
  Scenario: Celery test with rebooting machine
    Then I should be logged in to production within 30 seconds
    Then Images counter should be greater than 0 within 80 seconds
    When I click the button that contains "Machines"
    And I choose the "testingmachine" machine
    And I click the "Actions" button
    And I wait for 1 seconds
    And I click the "Reboot" button inside the "Actions" popup
    And I wait for 1 seconds
    And I click the "Yes" button
    And I wait for 2 seconds
    Then "testingmachine" machine state should be "running" within 200 seconds
