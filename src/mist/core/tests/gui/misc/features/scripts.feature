@scripts
Feature: Scripts

  Background:
    Given I am logged in to mist.core
    Given "EC2" cloud has been added

  @create-script
  Scenario: Add script
    When I visit the Scripts page after the Images counter has loaded
    And I click the button "Add Script"
    Then I expect for "add-script" panel to appear within max 4 seconds
    And I type "mytestscript" in input with id "script-name"
    When I click the "Select Source" button inside the "Add Script" panel
    And I click the "Inline" button inside the "Add Script" panel
    And I fill a specific script with "touch ~/kati" in the script textfield
    And I click the button "Add"
    Then I expect for "add-script" panel to disappear within max 4 seconds
    And I click the button "HOME"
    Then I expect for "home-page" page to appear within max 4 seconds
    And I click the button "MACHINES"
    Then I expect for "machine-list-page" page to appear within max 4 seconds
    When I choose the "mytestscript" machine
    And I click the button "Actions"
    Then I expect for "machine-power-popup-popup" popup to appear within max 4 seconds
    When I click the "Run Script" button inside the "Actions" popup
    Then I expect for "machine-run-script-popup" popup to appear within max 4 seconds
    And I expect for buttons inside "machine-run-script" to be clickable within max 5 seconds
    When I click the button by "machine-run-script-script" id_name
    And I wait for 2 seconds
    And I click the "mytestscript" button inside the "Run script" popup
    And I click the button "RUN"
    Then I expect for "machine-power-popup-popup" popup to disappear within max 4 seconds
    And I expect for "dialog-popup" popup to appear within max 40 seconds
    Then I expect for buttons inside "dialog-popup" to be clickable within max 4 seconds
    And  I click the button "OK"
    Then I expect for "dialog-popup" popup to disappear within max 4 seconds
    And I click the button "Shell"
    And I test the ssh connection and I check if my script succeeded
    And I wait for 3 seconds

  @edit-script
  Scenario: Rename script
    When I visit the Scripts page after the counter has loaded
    And I click the button "mytestscript"
    When I click the button "EDIT"
    Then I expect for "script-edit-popup-popup" popup to appear within max 6 seconds
    When I rename my script with "mytestscriptnew" name
    And I click the button "SAVE"
    Then I expect for "script-edit-popup-popup" popup to disappear within max 4 seconds
    And I wait for 3 seconds

  @delete-script
  Scenario: Delete script
    When I visit the Scripts page after the counter has loaded
    And I click the button "mytestscript"
    And I click the button "DELETE"
    Then I expect for "dialog-popup" popup to appear within max 4 seconds
    And I click the button "Yes"
    Then I expect for "dialog-popup" popup to disappear within max 4 seconds
