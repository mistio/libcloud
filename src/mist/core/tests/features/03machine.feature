Feature: Machine

    Background:
        Given a browser
        When I visit mist.io
        When I login as admin
        When I click Machines menu button
            Then I should see Machines menu
        
    
    @web
    Scenario: Create machine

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
        
            Then the launch button should be enabled
        When I launch the machine
            Then I should see the "Test-machine" machine button
                #And state label should say "pending"
        
        
    @web
    Scenario: Reboot machine
    
        When I click "Test-machine" machine button
            Then I should see the "Test-machine" machine menu
        When I click the "Power" button in "machines-button-power"
            Then the "Actions" popup should be active
        When I click the "Reboot" button in "dialog-single-power"
            Then the "Reboot Machine" popup should be active
             And the "Actions" popup should be hidden
        When I click the Yes button to reboot machine
            Then the "Reboot Machine" popup should be hidden
             #And state label of "Test-machine" should say "rebooting"
         
    
    @web
    Scenario: Add tag
    
        When I wait for 2 seconds
        When I click "Test-machine" machine button
            Then I should see the "Test-machine" machine menu
        When I click the "Tag" button in "machines-button-tags"
            Then the "Manage Tags" popup should be active
        When I type "test-tag" in tag input field
         And I click the "Add" button in "tag-add-wrapper"
         And I wait for 5 seconds
            Then I should see 1 tags
        When I click the "Back" button in "tag-back" 
            Then the "Manage Tags" popup should be hidden
             #And the "Test-machine" machine should have 1 tags
             #And the "Test-machine" machine should have a "test-tag" tag
         
        
    @web
    Scenario: Remove tag
 
        When I wait for 2 seconds
        When I click "Test-machine" machine button
            Then I should see the "Test-machine" machine menu
        When I click the "Tag" button in "machines-button-tags"
            Then the "Manage Tags" popup should be active
        When I click the X button on the no.0 tag
            Then I should see 0 tags
        When I click the "Back" button in "tag-back" 
            Then the "Manage Tags" popup should be hidden
             #And the "Test-machine" machine should have 0 tags
    
    
    @web
    Scenario: Execute command
 
    
    @web
    Scenario: Destroy machine
    
        When I click "Test-machine" machine button
            Then I should see "Test-machine" machine menu
        When I click the "Power" button in "machines-button-power"
            Then the "Actions" popup should be active
        When I click the "Destroy" button in "dialog-single-power"
            Then the "Destroy Machine" popup should be active
             And the "Actions" popup should be hidden
        When I click the Yes button to reboot machine  
            Then the "Destroy Machine" popup should be hidden
             #And state label "Test-machine" should say "pending"     
