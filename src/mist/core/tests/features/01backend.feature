Feature: Backend

    Background:
        Given a browser
        

    @web
    Scenario: Add backend
        When I visit mist.io
         And I login as admin
         And I click "Add backend" button in "add-backend-button"
            Then "add-backend" panel should be open
        When I click on the Select backend button
            Then I should see a list of backends
        When I click a Rackspace backend
         And I fill "create-backend-key" with valid apikey
         And I fill "create-backend-secret" with valid apisecret
         And I click "Add" button in "add-backend"
            Then "add-backend" panel should be closed
             And I should see 1 backend buttons
         
    
    @web
    Scenario: Disable backend
        When I visit mist.io
         And I login as admin
         And I click on the backend button no.0
            Then "edit-backend-popup" popup should be active
             And backend should be Enabled
        When I click on the state switch
            Then backend should be Disabled
        When I click "Back" button in "edit-backend"
            Then "edit-backend-popup" popup should be hidden
             And backend no.0 should be offline
    
    
    @web
    Scenario: Enable backend
        When I visit mist.io
         And I login as admin
         And I click on the backend button no.0
            Then "edit-backend-popup" popup should be active
             And backend should be Disabled
        When I click on the state switch
            Then backend should be Enabled
        When I click "Back" button in "edit-backend"
            Then "edit-backend-popup" popup should be hidden
             And backend no.0 should be online
             
            
    @web
    Scenario: Delete backend
        When I visit mist.io
         And I login as admin
         And I click on the backend button no.0
            Then "edit-backend-popup" popup should be active
        When I click "Delete" button in "edit-backend-popup"
         And I click "Yes" button in "edit-backend-popup"
            Then I should see 0 backend buttons
