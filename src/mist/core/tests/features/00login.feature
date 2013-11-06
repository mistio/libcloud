Feature: Sign Up


    Background:

        Given a browser
        When I visit mist.io
            Then I should see "Cloud management in your pocket!"

    @wip
    @web
    Scenario: test
        When I click the "SIGN UP FOR FREE" button
            Then I should see "Welcome to mist.io!"


    @web
    Scenario: Sign Up Success

        When I click the link with text "Sign Up for Free"
            Then I should see "Welcome to mist.io!"
        When I click the link with text "terms of service"
            Then I should see "PLEASE READ THE FOLLOWING TERMS"
        When I click outside of the popup
        And I fill in the sign up form
        And I click the "Sign Up" button
            Then I should see "Thanks for signing up!"
            And I should receive an email containing "The mist.io bot"
        When I click the link in the email I received
            Then I should see "Password set"
        When I fill in my password
        And I click the "OK" button
            Then I should see "mist.io"


    @web
    Scenario: Sign Up Failure / Already Signed Up

        When I click on the sign up button
            Then I should see "Welcome"
        When I fill in the sign up form
        And I click the "Sign Up" button
            Then I should see "Already registered!"


    @web
    Scenario: Login Success

        When I click the Login button
        And I fill in my email
        And I fill in my password
        And I click the "Login" button
            Then I should see "Add backend"


    @web
    Scenario: Login Failure / Wrong email

        When I click the Login button
        And I fill in a random email
        And I fill in my password
        And I click the "Login" button
            Then I should see "Authentication failed."


    @web
    Scenario: Login Failure / Wrong password

        When I click the Login button
        And I fill in my email
        And I fill in a random password
        And I click the "Login" button
            Then I should see "Authentication failed."
