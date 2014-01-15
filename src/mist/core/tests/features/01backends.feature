@wip
@backends
Feature: Backend


    Background:

        Given a browser
        Given credentials
        When I visit mist.io
        And I login as admin


    @web
    Scenario: Add backend

        When I click the "Add backend" button
            Then "Add backend" panel should be open
        When I click the "Select provider" collapsible
            Then I should see a list from "Select provider" collapsible
        When I click "EC2 AP NORTHEAST" from "Select provider" collapsible list
        And I use my EC2 credentials
        And I click the "Add" Button
            #Then "Add backend" panel should be closed
            Then I should see 1 backend buttons within 10 seconds


    @web
    Scenario: Disable backend

        When I click the "EC2 AP NORTHEAST" button
            Then "Edit backend" popup should be active
            And backend switch should be Enabled
        When I flip the backend switch
            Then backend switch should be Disabled
        When I click the "Back" button in "Edit backend"
            #Then "Edit backend" popup should be hidden
            #And backend no.0 should be offline
            Then backend no.0 should be offline

    @web
    Scenario: Enable backend

        When I click the "EC2 AP NORTHEAST" button
            Then "Edit backend" popup should be active
            And backend switch should be Disabled
        When I flip the backend switch
            Then backend switch should be Enabled
        When I click the "Back" button in "Edit backend"
            #Then "Edit backend" popup should be hidden
            Then backend no.0 should be online


    @web
    Scenario: Rename backend

        When I click the "EC2 AP NORTHEAST" button
            Then "Edit backend" popup should be active
        When I change the name of the backend to "Renamed Backend"
        And I wait for 2 seconds
        And I click the "Back" button
            Then I should see "Renamed Backend"

    @web
    Scenario: Delete backend

        When I click the "Renamed Backend" button
            Then "Edit backend" popup should be active
            And backend switch should be Enabled
        When I click the "Delete" button
        And I click the "Yes" button
        #And I wait until "Edit backend" popup is hidden
            Then I should see 0 backend buttons

    @web
    @baremetal
    Scenario: Add Bare Metal

        When I add my ssh Key
        And I visit mist.io

        When I click the "Add backend" button
            Then "Add backend" panel should be open
        When I click the "Select provider" collapsible
            Then I should see a list from "Select provider" collapsible
        When I click "Bare Metal Server" from "Select provider" collapsible list
        And I wait for 2 seconds
        And I use my BAREMETAL credentials
        And I click the "Add" Button
            Then I should see 1 backend buttons within 2 seconds

    @web
    @baremetal
    Scenario: Delete Bare Metal backend

        When I click the "localhost" button
            Then "Edit backend" popup should be active
            And backend switch should be Enabled
        When I click the "Delete" button
        And I click the "Yes" button
        #And I wait until "Edit backend" popup is hidden
            Then I should see 0 backend buttons

    @web
    Scenario: Delete SSH Key

        When I delete all keys