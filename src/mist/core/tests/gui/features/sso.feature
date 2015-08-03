@sso
Feature: SSO Login


    Background:
        When I visit mist.io
        Given There is no user in the db with email "GOOGLE_TEST_EMAIL"
        Given There is no user in the db with email "GITHUB_TEST_EMAIL"

    @web
    Scenario: Check that Both External Authentication Signup Buttons are visible

        When I click the "TRY NOW FOR FREE" button in the splash page
        Then I should see a header with title "Welcome to mist.io!"
        And I should see a button that contains "Sign up with Google"
        And I should see a button that contains "Sign up with Github"

    @web
    Scenario: Check that Both External Authentication Login Buttons are visible

        When I click the "SIGN IN" button in the splash page
        Then I should see a header with title "Sign in to your account"
        And I should see a button that contains "Sign in with Google"
        And I should see a button that contains "Sign in with Github"

    @web
    Scenario: Register with Google

        When I click the "TRY NOW FOR FREE" button in the splash page
        Then I should see a header with title "Welcome to mist.io!"
        And I wait for 1 seconds
        When I click the "Sign up with Google" button
        And I wait for 5 seconds
        Then I input my "GOOGLE_TEST_EMAIL" in the field with id "Email"
        And I press the button with id "next"
        And I wait for 1 seconds
        Then I input my "GOOGLE_TEST_EMAIL_PASSWORD" in the field with id "Passwd"
        And I press the button with id "signIn"
        And I wait for 20 seconds
        When I click the Gravatar
        When I click the "Logout" button
        And I wait for 3 seconds
        Then I should see a button that contains "TRY NOW FOR FREE"


    @web
    Scenario: Register with Github

        When I click the "TRY NOW FOR FREE" button in the splash page
        Then I should see a header with title "Welcome to mist.io!"
        And I wait for 1 seconds
        When I click the "Sign up with Github" button
        And I wait for 5 seconds
        Then I input my "GITHUB_TEST_EMAIL" in the field with id "login_field"
        Then I input my "GITHUB_TEST_EMAIL_PASSWORD" in the field with id "password"
        And I click the Sign In button in the Github form
        And I wait for 20 seconds
        When I click the Gravatar
        When I click the "Logout" button
        And I wait for 3 seconds
        Then I should see a button that contains "TRY NOW FOR FREE"
