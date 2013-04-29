Feature: Sign up

    Background:
        Given a browser
        Given a random email

    @web
    Scenario: Sign up success & subsequent failure
        When I visit mist.io
        Then I should see "Cloud management in your pocket!"
        When I click on the sign up button
        Then I should see "Request an invite"
        When I fill in my email
        Then I should receive an email containing "The mist.io bot"
        When I click the link in the email I received
        Then I should receive an email at "we@mist.io" containing "one step closer to world domination!"
        When I visit mist.io
        Then I should see "Cloud management in your pocket!"
        When I click on the sign up button
        Then I should see "Request an invite"
        When I fill in my email
        Then I should see "Already registered" within 2 seconds
        