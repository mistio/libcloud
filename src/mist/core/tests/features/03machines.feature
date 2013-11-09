Feature: Add Machines


    Background:

        Given a browser
        When I visit mist.io
        And I login as admin


    @web
    Scenario: Feature prerequisites

        Given credentials
        Given a EC2 backend


    @web
    Scenario: Create Machine

        When I click the Machines menu button
            Then I should see Machines menu
        When I click the "Create" button
            Then "Create Machine" panel should be open

        When I type "Test-machine2" in "1. Name:" field

            Then "Select Image" collapsible should be enabled
        When I click the "Select Image" collapsible
            Then I should see a list from "Select Image" collapsible
        When I click item no.0 from "Select Image" collapsible list

            Then "Select Size" collapsible should be enabled
        When I click the "Select Size" collapsible
            Then I should see a list from "Select Size" collapsible
        When I click item no.0 from "Select Size" collapsible list

            Then "Select Location" collapsible should be enabled
        When I click the "Select Location" collapsible
            Then I should see a list from "Select Location" collapsible
        When I click item no.0 from "Select Location" collapsible list

        When user with keys, Select Key collapsible should be enabeld
        When user with keys, click Select Key and select key no.0 
        When user with no keys, Generate Key collapsible should be enabled
        When user with no keys, click Generate Key

            Then the launch button should be enabled
        When I click the "Launch!" button
            #Then "Create Machine" panel should be closed
            Then I should see the "Test-machine2" machine button
            And the "Test-machine2" state label should say "pending"
            And the "Test-machine2" state label should say "running" within 600 seconds
            And the "Test-machine2" machine should be probed within 600 seconds


#    @web
#    Scenario: Reboot machine
#
#        When I click the Machines menu button
#        And I wait for 5 seconds
#            Then I should see Machines menu
#            And I should see the "Test-machine2" machine button
#            And the "Test-machine2" state label should say "running"
#        When I click "Test-machine2" machine button
#            Then I should see the "Test-machine2" machine menu
#        When I click the "Power" button
#        When I click the "Reboot" button
#            Then "Reboot Machine" popup should be active
#             And "Actions" popup should be hidden
#        When I click the "Yes" button
#            Then "Reboot Machine" popup should be hidden
#            And I should see Machines menu
#            And the "Test-machine2" state label should say "rebooting" within 10 seconds
#            And the "Test-machine2" state label should say "running" within 240 seconds
#                                                                    # max time needed so far : 161 sec


    @web
    Scenario: Shutdown

        When I click the Machines menu button
        And I wait for 5 seconds
            Then I should see Machines menu
            And I should see the "Test-machine2" machine button
            And the "Test-machine2" state label should say "running"
        When I click "Test-machine2" machine button
            Then I should see the "Test-machine2" machine menu
        When I click the "Power" button
        When I click the "Shutdown" button
            Then "Shutdown Machine" popup should be active
             And "Actions" popup should be hidden
        When I click the "Yes" button
            Then "Shutdown Machine" popup should be hidden
        When I click the "Machines" button
            Then I should see Machines menu
            And the "Test-machine2" state label should say "stopped" within 20 seconds


#    @web
#    Scenario: Add tag
#
#        When I click the Machines menu button
#            Then I should see Machines menu
#            And I should see the "Test-machine2" machine button
#            And the "Test-machine2" state label should say "stopped"
#        When I click "Test-machine2" machine button
#            Then I should see the "Test-machine2" machine menu
#        When I click the "Tag" button
#            Then "Manage Tags" popup should be active
#        When I type "test-tag" in tag input field
#         And I click the "Add" button
#         And I wait for 5 seconds
#            Then I should see 2 tags
#        When I click the "Back" button in "Manage Tags"
#            Then "Manage Tags" popup should be hidden
#        When I click the "Machines" button
#            Then I should see Machines menu
#            And the "Test-machine2" machine should have 3 tags


#    @web
#    Scenario: Remove tag
#
#        When I click the Machines menu button
#            Then I should see Machines menu
#            And I should see the "Test-machine2" machine button
#            And the "Test-machine2" state label should say "stopped"
#        When I click "Test-machine2" machine button
#            Then I should see the "Test-machine2" machine menu
#        When I click the "Tag" button 
#            Then "Manage Tags" popup should be active
#        When I click the X button on the no.0 tag
#        And I wait for 10 seconds
#            Then I should see 1 tags
#        When I click the "Back" button in "Manage Tags"
#            Then "Manage Tags" popup should be hidden
#        When I click the "Machines" button
#            Then I should see Machines menu
#             And the "Test-machine2" machine should have 2 tags


    @web
    Scenario: Start

        When I click the Machines menu button
            Then I should see Machines menu
            And I should see the "Test-machine2" machine button
            And the "Test-machine2" state label should say "stopped"
        When I click "Test-machine2" machine button
            Then I should see the "Test-machine2" machine menu
        When I click the "Power" button
        And I click the "Start" button
             Then "Actions" popup should be hidden
        When I click the "Machines" button
            Then I should see Machines menu
            And the "Test-machine2" state label should say "pending" within 20 seconds
            And the "Test-machine2" state label should say "running" within 300 seconds

    @web
    Scenario: Associate key / Existing key

        Given a key named "ExistingKey"
        When I click the Machines menu button
            Then I should see Machines menu
            And I should see the "Test-machine2" machine button
            And the "Test-machine2" state label should say "running"
        When I click "Test-machine2" machine button
            Then I should see the "Test-machine2" machine menu
        When I click the "1 keys" button
        And I click the "Associate" button
        And I click the "ExistingKey" unassociated key
            Then "ExistingKey" should be associated with the machine within 30 seconds


    @web
    Scenario: Associate key / New key

        When I click the Machines menu button
            Then I should see Machines menu
            And I should see the "Test-machine2" machine button
            And the "Test-machine2" state label should say "running"
        When I click "Test-machine2" machine button
            Then I should see the "Test-machine2" machine menu
        When I click the "2 keys" button
        And I click the "Associate" button
        And I click the "New key" unassociated key
            Then "Create key" popup should be active
        When I type "MyKey" in "Name:" field
        And I click the "Generate" button
        And I wait for 2 seconds
        And I click the "Create" button
            Then "MyKey" should be associated with the machine within 60 seconds


    @web
    Scenario: Disassociate keys / Extra keys

        When I click the Machines menu button
            Then I should see Machines menu
            And I should see the "Test-machine2" machine button
            And the "Test-machine2" state label should say "running"
        When I click "Test-machine2" machine button
            Then I should see the "Test-machine2" machine menu
        When I click the "3 keys" button

        And I click the "ExistingKey" associated key
            Then "Key Actions" popup should be active
        When I click the "Remove" button
            Then "Key Actions" popup should be hidden
            And "ExistingKey" should be disassociated from the machine within 60 seconds

        When I click the "MyKey" associated key
            Then "Key Actions" popup should be active
        When I click the "Remove" button
            Then "Key Actions" popup should be hidden
            And "MyKey" should be disassociated from the machine within 60 seconds


    @web
    Scenario: Disassociate keys / Last associated key

        When I click the Machines menu button
            Then I should see Machines menu
            And I should see the "Test-machine2" machine button
            And the "Test-machine2" state label should say "running"
        When I click "Test-machine2" machine button
            Then I should see the "Test-machine2" machine menu
        When I click the "1 keys" button

        And I click the "auto-generated-key" associated key
            Then "Key Actions" popup should be active
        When I click the "Remove" button
            Then "Key Actions" popup should be hidden
        When I wait for 1 seconds
            Then "Remove last key?" popup should be active
        When I click the "Yes" button
        And I wait for 20 seconds
            Then "Remove last key?" popup should be hidden
            And "auto-generated-key" should be disassociated from the machine within 60 seconds


    @web
    Scenario: Destroy machine

        When I click the Machines menu button
            Then I should see Machines menu
        When I click "Test-machine2" machine button
            Then I should see the "Test-machine2" machine menu
        When I click the "Power" button
        When I click the "Destroy" button
            Then "Destroy Machine" popup should be active
        When I click the "Yes" button
            Then "Destroy Machine" popup should be hidden
            And I should see Machines menu
            And the "Test-machine2" state label should say "terminated" within 600 seconds


    @web
    Scenario: Feature clean up

        When I delete all backends
        And I delete all keys
