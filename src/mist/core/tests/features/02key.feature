Feature: Key

    Background:
    
        Given a browser
        When I visit mist.io
         And I login as admin
         And I click Keys menu button
            Then I should see Keys menu
            
        
    @web
    Scenario: Add key
    
        When I click the "Create" button in "keys"
            Then the "Add key" popup should be active
        When I fill in "create-key-name" with "test-key"
         And I click the Generate button
            Then "textarea-public-key" should be filled
             And "textarea-private-key" should be filled
        When I press "create-key-ok"
            Then the "Add key" popup should be hidden
             And I should see 1 key buttons
             And key button no.0 should have the default tag
            
        
    @web
    Scenario: Set default key
    
        When I check Key no.0
         And I click the "Set default" button in "keys-button-associate"
            Then key button no.0 should have the default tag 
                
    
    @web
    Scenario: Delete key
    
        When I check Key no.0
         And I click the "Delete" button in "keys-button-delete"
            Then the "Delete Key" popup should be active
        When I click Yes button to delete key
            Then the "Delete Key" popup should be hidden
             And I should see 0 key buttons
