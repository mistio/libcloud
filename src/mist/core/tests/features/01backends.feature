Feature: Backend


    Background:

        Given a browser
        Given credentials
        When I visit mist.io
        And I login as admin


    @wip
    @web
    Scenario: Add backend

        When I click the "Add backend" button
            Then the "Add backend" panel should be open
        When I click the "Select provider" collapsible
        And I click item no.0 from "Select provider" collapsible list
        And I use my EC2_CREDENTIALS
        And I click the "Add" Button
        And I wait for 3 seconds
            Then the "Add backend" panel should be closed
            And I should see "EC2 AP NORTHEAST"


    @web
    Scenario: Disable backend

        When I click the backend button no.0
            Then "Edit backend" popup should be active
            And backend switch should be Enabled
        When I flip the backend switch
            Then backend switch should be Disabled
        When I click the "Back" button in "Edit backend"
            Then "Edit backend" popup should be hidden
            And backend no.0 should be offline


    @web
    Scenario: Enable backend

            Then backend no.0 should be offline
        When I click the backend button no.0
            Then "Edit backend" popup should be active
            And backend switch should be Disabled
        When I flip the backend switch
            Then backend switch should be Enabled
        When I click the "Back" button in "Edit backend"
            Then "Edit backend" popup should be hidden
            And backend no.0 should be online

    @web
    Scenario: Delete backend

        When I click the backend button no.0
            Then "Edit backend" popup should be active
        When I click the "Delete" button
        And I click the "Yes" button
            Then "Edit backend" popup should be hidden
            And I should see 0 backend buttons
