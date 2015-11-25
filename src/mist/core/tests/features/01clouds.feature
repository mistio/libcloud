@clouds
Feature: Cloud


    Background:
        Given "NinjaTester" as the persona
        When I visit mist.io
        And I login as admin


    @web
    Scenario: Add Cloud
        When I click the "Add cloud" button
        And I click the "Select provider" button
        And i click the "EC2 AP NORTHEAST" button
        And I use my "EC2" credentials
        And I click the "Add" button
        And I wait for 1 seconds
            Then I should see the "EC2 AP NORTHEAST" Cloud added within 60 seconds


    @web
    Scenario: Disable Cloud
        When I click the "EC2 AP NORTHEAST" button
        And I wait for 1 seconds
        When I flip the cloud switch
        And I wait for 1 seconds
        And I click the "Back" button
        And I wait for 5 seconds
            Then "EC2 AP NORTHEAST" cloud should be "offline"


    @web
    Scenario: Enable Cloud
        When I wait for 1 seconds
            Then "EC2 AP NORTHEAST" cloud should be "offline"
        When I click the "EC2 AP NORTHEAST" button
        And I wait for 1 seconds
        When I flip the cloud switch
        And I wait for 1 seconds
        And I click the "Back" button
        And I wait for 5 seconds
            Then "EC2 AP NORTHEAST" cloud should be "online"


    @web
    Scenario: Rename Cloud
        When I click the "EC2 AP NORTHEAST" button
        And I wait for 3 seconds
        And I change the name of the cloud to "New"
        And I wait for 5 seconds
            Then I should see the "New" Cloud added within 10 seconds


    @web
    Scenario: Delete Cloud
        When I click the "New" button
        And I wait for 1 seconds
        And I click the "Delete" button
        And I wait for 1 seconds
        And I click the "Yes" button
        And I wait for 3 seconds
            Then I should see the "New" Cloud deleted within 5 seconds


    @web
    @stress
    Scenario Outline: Add Rest of the Clouds
        When I click the "Add cloud" button
        And I click the "Select provider" button
        And i click the "<provider>" button
        And I use my "<credentials>" credentials
        And I click the "Add" button
        And I wait for 1 seconds
            Then I should see the "<provider>" Cloud added within 60 seconds

        Examples: Providers
        | provider          | credentials |
        | Rackspace DFW     | RACKSPACE   |
        | OpenStack         | OPENSTACK   |
        | SoftLayer         | SOFTLAYER   |
        | NephoScale        | NEPHOSCALE  |
        | Linode            | LINODE      |
        | HP Cloud US East  | HPCLOUD     |