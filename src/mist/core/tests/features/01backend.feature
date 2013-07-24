Feature: Backend

    Background:
        Given a browser


    @web
    Scenario: Add backend

        When I visit mist.io
         And I login as admin
         And I click the "Add backend" button in "add-backend-button"
            Then the "Add backend" panel should be open
        When I click the "Select backend" collapsible
            Then I should see a list from "Select backend" collapsible
        When I click item no.9 from the "Select backend" collapsible list
         And I type Rackspace apikey in "create-backend-key"
         And I type Rackspace apisecret in "create-backend-secret"
         And I press "create-backend-ok"
         And I wait for 1 seconds
            Then the "Add backend" panel should be closed
             And I should see 1 backend buttons


    @web
    Scenario: Disable backend

        When I visit mist.io
         And I login as admin
         And I click the backend button no.0
            Then the "Edit backend" popup should be active
             And backend switch should be Enabled
        When I click the backend switch
            Then backend switch should be Disabled
        When I click the "Back" button in "edit-backend"
            Then the "Edit backend" popup should be hidden
             And backend no.0 should be offline


    @web
    Scenario: Enable backend

        When I visit mist.io
         And I login as admin
         And I click the backend button no.0
            Then the "Edit backend" popup should be active
             And backend switch should be Disabled
        When I click the backend switch
            Then backend switch should be Enabled
        When I click the "Back" button in "edit-backend"
            Then the "Edit backend" popup should be hidden
             And backend no.0 should be online


    @web
    Scenario: Delete backend

        When I visit mist.io
         And I login as admin
         And I click the backend button no.0
            Then the "Edit backend" popup should be active
        When I press "backend-delete"
         And I wait for 1 seconds
         And I click Yes to remove backend
            Then the "Edit backend" popup should be hidden
             And I should see 0 backend buttons
