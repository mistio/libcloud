@sso
Feature: SSO Login


    Background:
        When I visit mist.io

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
    @wip
    Scenario: Register with Google

#        When I visit "GOOGLE_ACCOUNT_PAGE" until "history_state0" loads
#        And I wait for 2 seconds
#        Then I input my "GOOGLE_TEST_EMAIL" in the field with id "Email"
#        And I press the button with id "next"
#        And I wait for 1 seconds
#        Then I input my "GOOGLE_TEST_EMAIL_PASSWORD" in the field with id "Passwd"
#        And I press the button with id "signIn"
#        And I wait for 20 seconds

        When I click the "TRY NOW FOR FREE" button in the splash page
        Then I should see a header with title "Welcome to mist.io!"
        When I click the "Sign up with Google" button
        And I wait for 3 seconds
        Then I should see a header with title "Sign in with your Google Account"
        Then I input my "GOOGLE_TEST_EMAIL" in the field with id "Email"
        And I press the button with id "next"
        And I wait for 1 seconds
        Then I input my "GOOGLE_TEST_EMAIL_PASSWORD" in the field with id "Passwd"
        And I press the button with id "signIn"
        And I wait for 20 seconds




#        When I click the "SIGN IN" button
#            Then I should see "Sign in to your account"
#        When I click the "Sign in with Google" button
#        And I Wait for 5 seconds
#            Then I should see "Sign in with your Google Account"
#        When I fill in my google test mail
#        And I press the "Next" button
#            Then I should see "tester.mist.io@gmail.com" within 2 seconds
#        When I fill in my google password
#        And I click the "Sign in" button
#            Then I should see "mist.io" after 10 seconds
#        When I click my gravatar
