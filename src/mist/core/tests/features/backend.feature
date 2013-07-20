Feature: Backend

    Background:
        Given a browser
       
        
    @web
    Scenario: Add backend
        When I visit mist.io
         And I login as admin
         And I create 1 dummy backends
         # "backend_create_backend" checks for appropriate behaviour
         # so there is no need to add additional checks.
    
    
    @web
    @wip
    Scenario: Alternate backend state
        When I visit mist.io
         And I login as admin
         And I create 1 valid backends
         And I click on the backend button no.0
         And I wait for 1 seconds
            Then "edit-backend-popup" popup should be active
             And backend should be Enabled
        When I click on the state switch
         And I wait for 1 seconds
            Then backend should be Disabled
        When I wait for 1 seconds
         And I click on the state switch
         And I wait for 1 seconds
            Then backend should be Enabled
        When I press "back-button"
         And I wait for 1 seconds
            Then "edit-backend-popup" popup should be hidden
        
    
        
        
        
