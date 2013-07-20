Feature: Backend

    Background:
        Given a browser
        

    @web
    @wip
    Scenario: Add backend
        When I visit mist.io
         And I login as admin
         And I create 1 valid backends
         # "backend_create_backend" checks for appropriate behaviour
         # so there is no need to add checks.
         
    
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
