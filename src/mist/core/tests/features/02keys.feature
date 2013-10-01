Feature: Keys

    Background:
    
        Given a browser
        When I visit mist.io
        And I login as admin
        And I click Keys menu button
         
    
    @web
    Scenario: Create Key
            Then I should see Keys menu
        When I click the "Create" button
        When I fill in Key Name "Test1"
        When I click the "Generate" button
            Then I should see "Create"
        When I create the key
            Then I should see 1 key buttons
            
    
    @web
    Scenario: Delete Key
            Then I should see Keys menu
        When I click the "Create" button
        When I fill in Key Name "Testing"
        When I click the "Generate" button
            Then I should see "Create"
        When I create the key
            Then I should see 2 key buttons
            Then I should see the "Testing" key button
        When I click "Testing" key button
            Then I should see "Public Key"
        When I click the "Delete" button
        And I click the "Yes" button
            Then I should see "Keys"
            And I should see 1 key buttons
            
            
    