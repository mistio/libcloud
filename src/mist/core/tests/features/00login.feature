@login
@testserver3
Feature: Sign Up


    Background:

        Given a browser
        When I visit mist.io
            Then I should see "CLOUD MANAGEMENT IN YOUR POCKET"


    @web
    Scenario: Sign Up Success

            And I wait for 2 seconds
        When I click the "TRY NOW FOR FREE" button
        #When I click the link with text "TRY NOW FOR FREE"
            Then I should see "Welcome to mist.io!"
        When I click the link with text "terms of service"
            Then I should see "PLEASE READ THE FOLLOWING TERMS"
        When I click the "Back" button
        And I wait for 5 seconds
        And I fill in the sign up form
        And I wait for 2 seconds
        And I click the "Sign Up" button
        And I wait for 5 seconds
            Then I should see "Thanks for signing up!" within 30 seconds
            Then I should receive an email at "tester@mist.io" containing "The mist.io bot"
        When I click the link in the email I received at "tester@mist.io"
            Then I should see "CLOUD MANAGEMENT IN YOUR POCKET" within 40 seconds

    @web
    Scenario: Set/Forgot password

        When I click the "SIGN IN" button
        And I click Forgot my password
        And I wait for 2 seconds
        And I fill my email for forgotten password
        And I click the "OK" button
            Then I should see "Password reset requested" within 20 seconds
            Then I should receive an email at "tester@mist.io" containing "request to change your password"
        When I click the link in the email I received at "tester@mist.io"
            Then I should see "Password reset" within 10 seconds
        When I fill in my new password
        And I click the "OK" button
            Then I should see "Sign in to your account" within 10 seconds
        When I sign in for first time
        And I click the "Sign in" button
            Then I should see "mist.io" within 20 seconds



    @web
    Scenario: Sign Up Failure / Already Signed Up

        When I click the "TRY NOW FOR FREE" button
            Then I should see "Welcome to mist.io!"
        When I fill in the sign up form
        And I wait for 2 seconds
        And I click the "Sign Up" button
            Then I should see "Already registered!"


    @web
    Scenario: Login Success

        When I click the "SIGN IN" button
        And I fill in my email
        And I wait for 1 seconds
        And I fill in my password
        And I wait for 1 seconds
        And I click the "Sign in" button
            Then I should see "mist.io"


    @web
    Scenario: Login Failure / Wrong email

        When I click the "SIGN IN" button
        And I fill in a random email
        And I fill in my password
        And I click the "Sign in" button
            Then I should see "Authentication failed."


    @web
    Scenario: Login Failure / Wrong password

        When I click the "SIGN IN" button
        And I fill in my email
        And I fill in a random password
        And I click the "Sign in" button
            Then I should see "Authentication failed."
