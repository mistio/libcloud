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
        When I click the "Select backend" collapsible
            Then I should see a list from "Select backend" collapsible
        When I click item no.9 from "Select backend" collapsible list
         And I type a Rackspace apikey
         And I type a Rackspace apisecret
         And I click the "Add" button
            Then "Add backend" panel should be closed
             And I should see 1 backend buttons


    @web
    Scenario: Disable backend
            
            Then backend no.0 should be online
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
