Feature: Key

    Background:
    
        Given a browser
        When I visit mist.io
         And I login as admin
         And I click Keys menu button
            Then I should see Keys menu


    @web
    Scenario: Add key
    
        When I click the "Create" button
            Then "Add key" popup should be active
        When I type "my one and only key" in "Name:" field
         And I click the "Generate" button
         And I wait for 4 seconds
            Then "Public Key:" field should be filled
             And "Private Key:" field should be filled
        When I click the "Add" button
            Then "Add key" popup should be hidden
             And I should see 1 key buttons
             And key button no.0 should have the default tag


    @web
    Scenario: Set default key
    
        When I check Key no.0
         And I click the "Set default" button
            Then key button no.0 should have the default tag 


    @web
    Scenario: Delete key
    
        When I check Key no.0
         And I click the "Delete" button
            Then "Delete Key" popup should be active
        When I click the "Yes" button
            Then "Delete Key" popup should be hidden
             And I should see 0 key buttons
