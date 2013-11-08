Feature: Backend


    Background:

        Given a browser
        Given credentials
        When I visit mist.io
        And I login as admin


    @web
    Scenario: Add backend

        When I click the "Add backend" button
            Then the "Add backend" panel should be open
        When I click the "Select provider" collapsible
            Then I should see a list from "Select provider" collapsible
        When I click item no.0 from "Select provider" collapsible list
        And I use my EC2_CREDENTIALS
        And I click the "Add" Button
        And I wait for 1 seconds
            #Then the "Add backend" panel should be closed
            Then I should see 1 backend buttons


    @web
    Scenario: Disable backend

        When I click the "EC2 AP NORTHEAST" button
            Then the "Edit backend" popup should be active
            And backend switch should be Enabled
        When I flip the backend switch
            Then backend switch should be Disabled
        When I click the "Back" button in "Edit backend"
            Then the "Edit backend" popup should be hidden
            And backend no.0 should be offline


    @web
    Scenario: Enable backend

        When I click the "EC2 AP NORTHEAST" button
            Then the "Edit backend" popup should be active
            And backend switch should be Disabled
        When I flip the backend switch
            Then backend switch should be Enabled
        When I click the "Back" button in "Edit backend"
            Then the "Edit backend" popup should be hidden
            And backend no.0 should be online


    @web
    Scenario: Delete backend

        When I click the "EC2 AP NORTHEAST" button
            Then the "Edit backend" popup should be active
            And backend switch should be Enabled
        When I click the "Delete" button
        And I click the "Yes" button
        And I wait until "Edit backend" popup is hidden
            And I should see 0 backend buttons
