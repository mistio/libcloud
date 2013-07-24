Feature: Machine

    Background:
        Given a browser
        
        
    @web
    @wip
    Scenario: Temp scenario
        When I visit mist.io
         And I login as admin
         And I add one Rackspace backend 
          
    
    @web
    #@wip
    Scenario: Create machine
    
        When I visit mist.io
         And I login as admin 
         And I click Machines menu button
            Then I should see Machines menu
        When I click the "Create" button in "machines"
            Then I should see "Create Machine" within 5 seconds
        When I fill in "create-machine-name" with "Test-machine"
            
            Then the "Select Provider" collapsible should be enabled
        When I click the "Select Provider" collapsible
            Then I should see a list from "Select Provider" collapsible
        When I click item no.0 from the "Select Provider" collapsible list
        
            Then the "Select Image" collapsible should be enabled
        When I click the "Select Image" collapsible
            Then I should see a list from "Select Image" collapsible
        When I click item no.0 from the "Select Image" collapsible list
            Then the "Select Size" collapsible should be enabled
        When I click the "Select Size" collapsible
            Then I should see a list from "Select Size" collapsible
        When I click item no.0 from the "Select Size" collapsible list
            Then the "Select Location" collapsible should be enabled
        When I click the "Select Location" collapsible
            Then I should see a list from "Select Location" collapsible
        When I click item no.0 from the "Select Location" collapsible list
        
        When user with keys, Select Key collapsible should be enabeld
        When user with keys, click Select Key and select key no.0 
        When user with no keys, Generate Key collapsible should be enabled
        When user with no keys, click Generate Key
        
        When I wait for 4 seconds
            Then launch button should be enabled
        When I launch machine
            Then I should see a "Test-machine" machine button
        

    # INCOMPLETE SCENARIO
    @web
    @wip
    Scenario: Reboot machine
    
        When I visit mist.io
         And I login as admin
         And I click Machines menu button
            Then I should see Machines menu
        When I wait for 4 seconds
         And I click "Test-machine" machine button
            Then I should see "Test-machine" machine menu
        When I click the "Power" button in "machines-button-power"
            Then the "Actions" popup should be active
        When I click the "Reboot" button in "dialog-single-power"
            Then the "Reboot Machine" popup should be active
             And the "Actions" popup should be hidden
        When I click the "Yes" button in "dialog-confirm"
            Then the "Reboot Machine" popup should be hidden
         
    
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
            Then I should see Machines menu
        When I wait for 5 seconds
         And I click "Test-machine" machine button
            Then I should see "Test-machine" machine menu
        When I click "Power" button in "machines-button-power"
         And I click "Destroy" button in "dialog-single-power"
         And I click "Yes" button in "dialog-confirm"    
