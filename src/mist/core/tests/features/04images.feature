@wip
@images
Feature: Images Actions


    Background:

        Given a browser
        When I visit mist.io
        And I login as admin


    @web
    Scenario: Feature prerequisites

        Given credentials
        When I click the Images menu button
        Given a EC2 backend
        #Given a key named "Testing Key"


    @web
    Scenario: Filter Image

        When the images are loaded
        And I click the Images menu button
            Then I should see a list of images
        When I type "SUSE" into the filter field
        And I wait for 2 seconds
            Then the no.0 image should be "SUSE"


    @web
    Scenario: Advanced Search

        When the images are loaded
        And I click the Images menu button
            Then I should see a list of images
        When I type "django" into the filter field
        And I wait for 2 seconds
        And I click the "Continue search on server..." button
        And I wait for 30 seconds
            Then the no.0 image should be "django"


    @web
    Scenario: Star Image

        When the images are loaded
        And I click the Images menu button
            Then I should see a list of images
        When I type "SUSE" into the filter field
        And I wait for 2 seconds
            Then the no.0 image should be "SUSE"
        When I star the no.0 "SUSE" image
        And I visit mist.io
        And the images are loaded
        And I click the Images menu button
            Then the no.0 image should be "SUSE"


    @web
    Scenario: Star Image from advanced search

        When the images are loaded
        And I click the Images menu button
            Then I should see a list of images
        When I type "django" into the filter field
        And I wait for 2 seconds
        And I click the "Continue search on server..." button
        And I wait for 30 seconds
            Then the no.0 image should be "django"
        When I star the no.0 "django" image
        And I visit mist.io
        And the images are loaded
        And I click the Images menu button
            Then the no.1 image should be "django"


    @web
    Scenario: Create Machine from starred image

        When the images are loaded
        And I click the Images menu button
            Then I should see a list of images
        When I type "Amazon" into the filter field
        And I wait for 2 seconds
            Then the no.0 image should be "Amazon"
        When I star the no.0 "Amazon" image
        And I visit mist.io
        And the images are loaded
        And I click the Images menu button
            Then the no.1 image should be "Amazon"
        When I click on the no.1 Image button
            Then "Create Machine" panel should be open

        When I type "TESTMACHINEIMAGES" in "1. Name:" field

            Then "Select Size" collapsible should be enabled
        When I click the "Select Size" collapsible
            Then I should see a list from "Select Size" collapsible
        When I click item no.0 from "Select Size" collapsible list

            Then "Select Location" collapsible should be enabled
        When I click the "Select Location" collapsible
            Then I should see a list from "Select Location" collapsible
        When I click item no.0 from "Select Location" collapsible list

        When I click the "Generate Key" collapsible
        And I wait for 5 seconds

            Then the launch button should be enabled
        When I click the "Launch!" button
            #Then "Create Machine" panel should be closed
            Then I should see the "TESTMACHINEIMAGES" machine button
            And the "TESTMACHINEIMAGES" state label should say "pending" within 60 seconds
            And I wait for 30 seconds
            And the "TESTMACHINEIMAGES" state label should say "running" within 600 seconds
            And I wait for 30 seconds
            And the "TESTMACHINEIMAGES" machine should be probed within 600 seconds

        When I click "TESTMACHINEIMAGES" machine button
            Then I should see the "TESTMACHINEIMAGES" machine menu
        When I click the "Power" button
        When I click the "Destroy" button
            Then "Destroy Machine" popup should be active
        When I click the "Yes" button
            #Then "Destroy Machine" popup should be hidden
            Then I should see Machines menu
            And the "TESTMACHINEIMAGES" state label should say "terminated" within 600 seconds


    @web
    Scenario: Feature clean up

        When I delete all backends
        And I delete all keys
