Feature: Add Backends

    Background:
    
        Given a browser
        Given credentials
        When I visit mist.io
        And I login as admin


    @web
    Scenario: Create backend EC2 AP NORTHEAST
        
        When I click the "Add backend" button
            Then "Add backend" panel should be open
        When I click the "Select provider" collapsible
        And I click item no.0 from "Select provider" collapsible list
        And I use my EC2_CREDENTIALS
        And I click the "Add" Button
            Then I should see "EC2 AP NORTHEAST"


    @web
    Scenario: Create backend EC2 AP SOUTHEAST
        
        When I click the "Add backend" button
            Then "Add backend" panel should be open
        When I click the "Select provider" collapsible
        And I click item no.1 from "Select provider" collapsible list
        And I use my EC2_CREDENTIALS
        And I click the "Add" Button
            Then I should see "EC2 AP SOUTHEAST"


    @web
    Scenario: Create backend EC2 AP Sydney
        
        When I click the "Add backend" button
            Then "Add backend" panel should be open
        When I click the "Select provider" collapsible
        And I click item no.2 from "Select provider" collapsible list
        And I use my EC2_CREDENTIALS
        And I click the "Add" Button
            Then I should see "EC2 AP Sydney"
            
            
    @web
    Scenario: Create backend EC2 EU Ireland
        
        When I click the "Add backend" button
            Then "Add backend" panel should be open
        When I click the "Select provider" collapsible
        And I click item no.3 from "Select provider" collapsible list
        And I use my EC2_CREDENTIALS
        And I click the "Add" Button
            Then I should see "EC2 EU Ireland"


    @web
    Scenario: Create backend EC2 SA EAST
        
        When I click the "Add backend" button
            Then "Add backend" panel should be open
        When I click the "Select provider" collapsible
        And I click item no.4 from "Select provider" collapsible list
        And I use my EC2_CREDENTIALS
        And I click the "Add" Button
            Then I should see "EC2 SA EAST"      


    @web
    Scenario: Create backend EC2 US EAST
        
        When I click the "Add backend" button
            Then "Add backend" panel should be open
        When I click the "Select provider" collapsible
        And I click item no.5 from "Select provider" collapsible list
        And I use my EC2_CREDENTIALS
        And I click the "Add" Button
            Then I should see "EC2 US EAST"


    @web
    Scenario: Create backend EC2 US WEST
        
        When I click the "Add backend" button
            Then "Add backend" panel should be open
        When I click the "Select provider" collapsible
        And I click item no.6 from "Select provider" collapsible list
        And I use my EC2_CREDENTIALS
        And I click the "Add" Button
            Then I should see "EC2 US WEST"


    @web
    Scenario: Create backend EC2 US WEST OREGON
        
        When I click the "Add backend" button
            Then "Add backend" panel should be open
        When I click the "Select provider" collapsible
        And I click item no.7 from "Select provider" collapsible list
        And I use my EC2_CREDENTIALS
        And I click the "Add" Button
            Then I should see "EC2 US WEST OREGON"


    @web
    Scenario: Create backend Rackspace DFW
        
        When I click the "Add backend" button
            Then "Add backend" panel should be open
        When I click the "Select provider" collapsible
        And I click item no.11 from "Select provider" collapsible list
        And I use my RACKSPACE_CREDENTIALS
        And I click the "Add" Button
            Then I should see "Rackspace DFW"


    @web
    Scenario: Create backend Rackspace ORD
        
        When I click the "Add backend" button
            Then "Add backend" panel should be open
        When I click the "Select provider" collapsible
        And I click item no.12 from "Select provider" collapsible list
        And I use my RACKSPACE_CREDENTIALS
        And I click the "Add" Button
            Then I should see "Rackspace ORD"


    @web
    Scenario: Create backend Rackspace LON
        
        When I click the "Add backend" button
            Then "Add backend" panel should be open
        When I click the "Select provider" collapsible
        And I click item no.13 from "Select provider" collapsible list
        And I use my RACKSPACE_CREDENTIALS
        And I click the "Add" Button
            Then I should see "Rackspace LON"


    @web
    Scenario: Create backend Rackspace US (OLD)
        
        When I click the "Add backend" button
            Then "Add backend" panel should be open
        When I click the "Select provider" collapsible
        And I click item no.14 from "Select provider" collapsible list
        And I use my RACKSPACE_CREDENTIALS
        And I click the "Add" Button
            Then I should see "Rackspace US (OLD)"


    @web
    Scenario: Create backend Rackspace UK (OLD)
        
        When I click the "Add backend" button
            Then "Add backend" panel should be open
        When I click the "Select provider" collapsible
        And I click item no.15 from "Select provider" collapsible list
        And I use my RACKSPACE_CREDENTIALS
        And I click the "Add" Button
            Then I should see "Rackspace UK (OLD)"


    @web
    Scenario: Create backend Rackspace AU
        
        When I click the "Add backend" button
            Then "Add backend" panel should be open
        When I click the "Select provider" collapsible
        And I click item no.16 from "Select provider" collapsible list
        And I use my RACKSPACE_CREDENTIALS
        And I click the "Add" Button
            Then I should see "Rackspace AU"
