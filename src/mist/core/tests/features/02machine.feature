Feature: Machine

    Background:
        Given a browser
        
    @web
    @wip
    Scenario: Temp scenario
        When I visit mist.io
         And I login as admin
         And I create 1 valid backends 
          
    
    @web
    @wip
    Scenario: Create machine
        When I visit mist.io
         And I login as admin 
         And I click Machines button
            Then I should see Machines menu
        When I click "Create" button in "machines"
            Then I should see "Create Machine" within 2 seconds
        
        When I fill in "create-machine-name" with "Test-machine"
            Then "Select Provider" collapsible should be enabled
        When I click "Select Provider" collapsible
            Then I should see a list from "Select Provider" collapsible
        When I select list item no.0 from "Select Provider" collapsible
            Then "Select Image" collapsible should be enabled
        When I click "Select Image" collapsible
            Then I should see a list from "Select Image" collapsible
        When I select list item no.0 from "Select Image" collapsible 
            Then "Select Size" collapsible should be enabled
        When I click "Select Size" collapsible
            Then I should see a list from "Select Size" collapsible
        When I select list item no.0 from "Select Size" collapsible
            Then "Select Location" collapsible should be enabled
        When I click "Select Location" collapsible
            Then I should see a list from "Select Location" collapsible
        When I select list item no.0 from "Select Location" collapsible
        
        When user with keys, Select Key collapsible should be enabeld
        When user with keys, click Select Key and select a key  
        When user with no keys, Generate Key collapsible should be enabled
        When user with no keys, click Generate Key
        
        When I wait for 4 seconds
            Then launch button should be enabled
        When I launch machine
            Then I should see a "Test-machine" machine button
        
    #INCOMPLETE SCENARIO
    @web
    @wip
    Scenario: Reboot machine
        When I visit mist.io
         And I login as admin
         And I click Machines button
            Then I should see Machines menu
        When I click "Test-machine" machine button
            #Then I should see "Test-machine" machine menu
        When I click "Power" in "machines-button-power"
         And I click "Reboot" in "machines-button-power"
         
 
    
    @web
    Scenario: Add tag
 
    
    @web
    Scenario: Remove tag
 
    
    @web
    Scenario: Execute command
 
    
    #INCOMPLETE SCENARIO
    @web
    @wip
    Scenario: Destroy machine
        When I visit mist.io
         And I login as admin
         And I click Machines button
         
         
         
         
         
         
         
         
