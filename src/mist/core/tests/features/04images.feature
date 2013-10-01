Feature: Images Actions

    Background:
    
        Given a browser
        Given credentials
        When I visit mist.io
        And I login as admin
        Given a EC2 backend
        Given A key named "Testing Key"
        
        
    @web
    Scenario: List Images
        When the images are loaded
        And I click the Images menu button
            Then I should see a list of images
        When I click the backend button no.0
            Then "Edit backend" popup should be active
        When I click the "Delete" button
        And I click the "Yes" button
            Then "Edit backend" popup should be hidden
            And I should see 0 backend buttons            
            
            
    @web
    Scenario: Search for Image
        When the images are loaded
        And i click the Images menu button
            Then I should see a list of images
        When I search for SUSE image
        And I wait for 3 seconds
            Then the first image should be SUSE
        When I click the "Home" button
        When I click the backend button no.0
            Then "Edit backend" popup should be active
        When I click the "Delete" button
        And I click the "Yes" button
            Then "Edit backend" popup should be hidden
            And I should see 0 backend buttons
            
            
    @web
    Scenario: Advanced Search
        When the images are loaded
        And i click the Images menu button
            Then I should see a list of images
        When I search for django image
        And I wait for 2 seconds
        And I click the "Continue search on server..." button
        And I wait for 30 seconds 
            Then the first result should be django 
        When I click the "Home" button
        When I click the backend button no.0
            Then "Edit backend" popup should be active
        When I click the "Delete" button
        And I click the "Yes" button
            Then "Edit backend" popup should be hidden
            And I should see 0 backend buttons
            
            
    @web
    Scenario: Star Image
        When the images are loaded
        And i click the Images menu button
            Then I should see a list of images
        When I search for SUSE image
        And I wait for 3 seconds
            Then the first image should be SUSE
        When I star the first SUSE image
        And I click the "Home" button
        And the images are loaded
        And  i click the Images menu button
            Then the first result should be SUSE
        When I click the "Home" button
        When I click the backend button no.0
            Then "Edit backend" popup should be active
        When I click the "Delete" button
        And I click the "Yes" button
            Then "Edit backend" popup should be hidden
            And I should see 0 backend buttons
            
            
    @web
    Scenario: Star Image from advanced search
        When the images are loaded
        And i click the Images menu button
            Then I should see a list of images
        When I search for django image
        And I wait for 2 seconds
        And I click the "Continue search on server..." button
        And I wait for 30 seconds 
            Then the first result should be django
        When I star the first django image
        And I click the "Home" button
        And the images are loaded
        And i click the Images menu button
            Then the first image should be django
        When I click the "Home" button
        When I click the backend button no.0
            Then "Edit backend" popup should be active
        When I click the "Delete" button
        And I click the "Yes" button
            Then "Edit backend" popup should be hidden
            And I should see 0 backend buttons
            
            
    @web
    @wip
    Scenario: Create Machine from starred image
        When the images are loaded
        And i click the Images menu button
            Then I should see a list of images
        When I search for Amazon image
        And I wait for 3 seconds
            Then the first image should be Amazon
        When I star the first Amazon image
        And I click the "Home" button
        And the images are loaded
        And  i click the Images menu button
            Then the first result should be Amazon
        When I click on the first Image button
            Then "Create Machine" panel should be open
            
        When I type "Auto_Test" in "1. Name:" field
            Then "Select Size" collapsible should be enabled
        When I click the "Select Size" collapsible
            Then I should see a list from "Select Size" collapsible
        When I click item no.0 from "Select Size" collapsible list
        
            Then "Select Location" collapsible should be enabled
        When I click the "Select Location" collapsible
            Then I should see a list from "Select Location" collapsible
        When I click item no.0 from "Select Location" collapsible list
        
        When user with keys, Select Key collapsible should be enabeld
        When user with keys, click Select Key and select key no.0 
        When user with no keys, Generate Key collapsible should be enabled
        When user with no keys, click Generate Key
        
            Then the launch button should be enabled
        When I click the "Launch!" button
            Then "Create Machine" panel should be closed
            And I should see the "Auto_Test" machine button
            And the "Auto_Test" state label should say "pending"
            And the "Auto_Test" state label should say "running" within 600 seconds

        When I click "Auto_Test" machine button
            Then I should see the "Auto_Test" machine menu
        When I click the "Power" button
        When I click the "Destroy" button
            Then "Destroy Machine" popup should be active
        When I click the "Yes" button
            Then "Destroy Machine" popup should be hidden
            And "Auto_Test" machine should be deleted within 120 seconds            

        When I click the "Home" button
        When I click the backend button no.0
            Then "Edit backend" popup should be active
        When I click the "Delete" button
        And I click the "Yes" button
            Then "Edit backend" popup should be hidden
            And I should see 0 backend buttons            