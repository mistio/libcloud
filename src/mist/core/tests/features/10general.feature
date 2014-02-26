@general
@testserver1
Feature: Genaral Testing of mist.core

    Background:

        Given a browser
        When I visit mist.io
        And I login as admin

    @web
    Scenario: Test that I can access pages

        When I click the "Machines" button
            Then I should see "Create" within 10 seconds

        When I click the "Home" button
            Then I should see "mist.io" within 10 seconds
        When I click the "Images" button
            Then I should see "Continue search" within 10 seconds

        When I click the "Home" button
            Then I should see "mist.io" within 10 seconds
        When I click the "Keys" button
            Then I should see "Add" within 10 seconds

        When I visit "http://localhost:6543/account"
        And I login as admin
            Then I should see "mist.io - account settings" within 10 seconds

        When I visit "http://localhost:6543/manage"
        #And I login as admin
            Then I should see "mist.io - management interface" within 10 seconds
