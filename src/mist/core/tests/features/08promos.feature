@slow
Feature: Promos


    Background:

        Given a browser
        Given a new random mail
        When I visit mist.io
            Then I should see "Cloud management in your pocket!"


    @web
    Scenario: No promo / Sign Up For Free

            And I wait for 2 seconds
        When I click the link with text "Sign Up for Free"
            Then I should see "Welcome to mist.io!"
        When I click the link with text "terms of service"
            Then I should see "PLEASE READ THE FOLLOWING TERMS"
        When I click outside of the popup
        And I wait for 5 seconds
        And I fill in the sign up form
        And I wait for 2 seconds
        And I click the "Sign Up" button in "Welcome to mist.io!"
        And I wait for 5 seconds
            Then I should receive an email containing "The mist.io bot"
        When I click the link in the email I received
            Then I should see "Password set"
        When I fill in my password
        And I click the "OK" button
        And I wait for 3 seconds
            Then I should see "mist.io"
            Then I should see "In order to give you a taste of our monitoring services, we assigned you a trial."
            Then I should see "To manage your account settings click "Me" > "My account"."


    @web
    Scenario: No promo / Get it / Lite

            And I wait for 2 seconds
        When I click the link with text "Pricing"
        And I wait for 5 seconds
            Then I should see "Pricing"
            Then I should see "Not sure yet ?"
        When I click the "Lite" get it button
            Then I should see "Welcome to mist.io!"
        When I click the link with text "terms of service"
            Then I should see "PLEASE READ THE FOLLOWING TERMS"
        When I click outside of the popup
        And I wait for 5 seconds
        And I fill in the sign up form
        And I wait for 2 seconds
        And I click the "Sign Up" button in "Welcome to mist.io!"
        And I wait for 5 seconds
            Then I should receive an email containing "The mist.io bot"
        When I click the link in the email I received
            Then I should see "Password set"
        When I fill in my password
        And I click the "OK" button
        And I wait for 3 seconds
            Then I should see "mist.io"
            Then I should see "You have chosen the "Lite" plan, but in order to give you a taste of our monitoring services, we assigned you a trial."
            Then I should see "It is completely free and lasts for 15 days, enjoy!"
            Then I should see "To manage your account settings click "Me" > "My account"."


    @web
    Scenario: No promo / Get it / Basic

            And I wait for 2 seconds
        When I click the link with text "Pricing"
        And I wait for 5 seconds
            Then I should see "Pricing"
            Then I should see "Not sure yet ?"
        When I click the "Basic" get it button
            Then I should see "Welcome to mist.io!"
        When I click the link with text "terms of service"
            Then I should see "PLEASE READ THE FOLLOWING TERMS"
        When I click outside of the popup
        And I wait for 5 seconds
        And I fill in the sign up form
        And I wait for 2 seconds
        And I click the "Sign Up" button in "Welcome to mist.io!"
        And I wait for 5 seconds
            Then I should receive an email containing "The mist.io bot"
        When I click the link in the email I received
            Then I should see "Password set"
        When I fill in my password
        And I click the "OK" button
        And I wait for 3 seconds
            Then I should see "mist.io - account settings"
            Then I should see "Loading"
        When I wait for 5 seconds
            Then I should not see "Loading"


    @web
    Scenario: No promo / Get it / Startup

            And I wait for 2 seconds
        When I click the link with text "Pricing"
        And I wait for 5 seconds
            Then I should see "Pricing"
            Then I should see "Not sure yet ?"
        When I click the "Startup" get it button
            Then I should see "Welcome to mist.io!"
        When I click the link with text "terms of service"
            Then I should see "PLEASE READ THE FOLLOWING TERMS"
        When I click outside of the popup
        And I wait for 5 seconds
        And I fill in the sign up form
        And I wait for 2 seconds
        And I click the "Sign Up" button in "Welcome to mist.io!"
        And I wait for 5 seconds
            Then I should receive an email containing "The mist.io bot"
        When I click the link in the email I received
            Then I should see "Password set"
        When I fill in my password
        And I click the "OK" button
        And I wait for 3 seconds
            Then I should see "mist.io - account settings"
            Then I should see "Loading"
        When I wait for 5 seconds
            Then I should not see "Loading"

    @wip
    @web
    Scenario: No promo / Get Free Trial

            And I wait for 2 seconds
        When I click the link with text "Pricing"
        And I wait for 5 seconds
            Then I should see "Pricing"
            Then I should see "Not sure yet ?"
        When I click the link with text "Get Free Trial"
            Then I should see "Welcome to mist.io!"
        When I click the link with text "terms of service"
            Then I should see "PLEASE READ THE FOLLOWING TERMS"
        When I click outside of the popup
        And I wait for 5 seconds
        And I fill in the sign up form
        And I wait for 2 seconds
        And I click the "Sign Up" button in "Welcome to mist.io!"
        And I wait for 5 seconds
            Then I should receive an email containing "The mist.io bot"
        When I click the link in the email I received
            Then I should see "Password set"
        When I fill in my password
        And I click the "OK" button
        And I wait for 3 seconds
            Then I should see "mist.io"
            Then I should see "Enjoy your 15-day trial, it's totaly free!"
            Then I should see "To manage your account settings click "Me" > "My account"."
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            