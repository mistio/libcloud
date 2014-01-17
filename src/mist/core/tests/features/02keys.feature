@wip
@keys
Feature: Keys


    Background:

        Given a browser
        When I visit mist.io
        And I login as "keys" admin
        And I click the Keys menu button
            Then I should see the Keys menu


    @web
    Scenario: Create Key

        When I press the Create button
            Then "Create key" popup should be active
        When I type "TESTINGKEY" in "Name:" field
        And I click the "Generate" button
        And I wait for 2 seconds
        And I click the "Create" button
        And I wait until "Create key" popup is hidden
            Then I should see the "TESTINGKEY" key button


    @web
    Scenario: Rename Key

        When I click "TESTINGKEY" key button
        And I click the "Rename" button
        And I type "RenamedKey" in "New name:" field
        And I click the "Save" button
        And I click the "Keys" button
            Then I should see the "RenamedKey" key button
            And I should not see the "TESTINGKEY" key button


    @web
    Scenario: Delete Key

            Then I should see the "RenamedKey" key button
        When I click "RenamedKey" key button
            Then I should see "Public Key"
        When I click the "Delete" button
        And I click the "Yes" button
            Then I should see the Keys menu
            And I should not see the "RenamedKey" key button

