Feature: Machine

    Background:
    
        Given a browser
        When I visit mist.io
        When I login as admin
    
    
    @web
    @wip
    Scenario: Help scenario
    
        # This feature needs an existing backend to work
        When I add one Rackspace backend
        ###
    
    
    @web
    @wip
    Scenario: Create machine
           
        When I click Machines menu button
            Then I should see Machines menu
        When I click the "Create" button
            Then "Create Machine" panel should be open
        
        When I type "Test-machine" in "1. Name:" field
        
            Then "Select Provider" collapsible should be enabled
        When I click the "Select Provider" collapsible
            Then I should see a list from "Select Provider" collapsible
        When I click item no.0 from "Select Provider" collapsible list
        
            Then "Select Image" collapsible should be enabled
        When I click the "Select Image" collapsible
            Then I should see a list from "Select Image" collapsible
        When I click item no.0 from "Select Image" collapsible list
        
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
             And I should see the "Test-machine" machine button
             And the "Test-machine" state label should say "pending"
             And the "Test-machine" state label should say "running" within 600 seconds
                                                                     # max time needed so far : 420 sec
               
    @web
    Scenario: Reboot machine
    
        When I click Machines menu button
            Then I should see Machines menu
             And I should see the "Test-machine" machine button
             And the "Test-machine" state label should say "running"
        When I click "Test-machine" machine button
            Then I should see the "Test-machine" machine menu
        When I click the "Power" button
            Then "Actions" popup should be active
        When I click the "Reboot" button
            Then "Reboot Machine" popup should be active
             And "Actions" popup should be hidden
        When I click the "Yes" button
            Then "Reboot Machine" popup should be hidden
             And I should see Machines menu
             And the "Test-machine" state label should say "rebooting" within 10 seconds
             And the "Test-machine" state label should say "running" within 240 seconds
                                                                    # max time needed so far : 161 sec
         
    
    @web
    Scenario: Add tag
    
        When I click Machines menu button
            Then I should see Machines menu
             And I should see the "Test-machine" machine button
             And the "Test-machine" state label should say "running"
        When I click "Test-machine" machine button
            Then I should see the "Test-machine" machine menu
        When I click the "Tag" button
            Then "Manage Tags" popup should be active
        When I type "test-tag" in tag input field
         And I click the "Add" button
         And I wait for 5 seconds
            Then I should see 1 tags
        When I click the "Back" button in "Manage Tags" 
            Then "Manage Tags" popup should be hidden
        When I click the "Machines" button
            Then I should see Machines menu
             And the "Test-machine" machine should have 2 tags
    
         
        
    @web
    Scenario: Remove tag
 
        When I click Machines menu button
            Then I should see Machines menu
             And I should see the "Test-machine" machine button
             And the "Test-machine" state label should say "running"
        When I click "Test-machine" machine button
            Then I should see the "Test-machine" machine menu
        When I click the "Tag" button 
            Then "Manage Tags" popup should be active
        When I click the X button on the no.0 tag
            Then I should see 0 tags
        When I click the "Back" button in "Manage Tags"
            Then "Manage Tags" popup should be hidden
        When I click the "Machines" button
            Then I should see Machines menu
             And the "Test-machine" machine should have 1 tags
    
    
    @web
    Scenario: Execute command
 
    
    @web
    @wip
    Scenario: Destroy machine
    
        When I click Machines menu button
            Then I should see Machines menu
        When I click "Test-machine" machine button
            Then I should see the "Test-machine" machine menu
        When I click the "Power" button
            Then "Actions" popup should be active
        When I click the "Destroy" button
            Then "Destroy Machine" popup should be active
             And "Actions" popup should be hidden
        When I click the "Yes" button
            Then "Destroy Machine" popup should be hidden
             And "Test-machine" machine should be deleted within 120 seconds  
