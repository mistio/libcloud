Feature: Sign up


    Background:
    
        Given a browser
        When I visit mist.io
        

    @web
    Scenario: Sign up success
  
            Then I should see "Cloud management in your pocket!"
        When I click on the sign up button
            Then I should see "Request an invite"
        When I fill in my email
            Then I should receive an email containing "The mist.io bot"
        When I click the link in the email I received
            Then I should see "Thank you" within 2 seconds        
             And I should receive an email at "we@mist.io" containing "one step closer to world domination!"
        
        
    @web
    Scenario: Sign up failure
    
            Then I should see "Cloud management in your pocket!"
        When I click on the sign up button
            Then I should see "Request an invite"
        When I fill in my email
            Then I should see "Already registered" within 2 seconds
        
        
    @web
    Scenario: Invite signedup user
    
        When I login as admin
            Then I should see "Add backend" within 5 seconds
        When I visit the management interface
            Then I should see "management interface" within 5 seconds
        When I invite my user
            Then I should receive an email containing "We are excited to invite you"
        When I logout
         And I click the link in the email I received
            Then I should see "password" within 5 seconds
        When I click the link in the email I received
            Then I should see "Password set" within 5 seconds
        When I set my password
            Then I should see "Add backend" within 5 seconds
        When I logout
            Then I should see "Cloud management in your pocket!" within 2 seconds
        
        
    @web
    Scenario: Delete user
    
        When I login as admin
            Then I should see "Add backend" within 5 seconds
        When I visit the management interface
            Then I should see "management interface" within 5 seconds
        When I delete my user


    @web
    Scenario: Login failure
    
        When I login as user
            Then I should see "Authentication failed" within 2 seconds
        
            
    @web
    Scenario: Reinvite user
    
        When I login as admin
            Then I should see "Add backend" within 5 seconds
        When I visit the management interface
            Then I should see "management interface" within 10 seconds    
        When I invite my user
            Then I should receive an email containing "We are excited to invite you" 
        When I logout
         And I click the link in the email I received
            Then I should see "password" within 5 seconds
        When I click the link in the email I received
            Then I should see "Password set" within 5 seconds
        When I set my password
            Then I should see "Add backend" within 5 seconds  
        When I logout


    @web
    Scenario: Login success
    
        When I login as user
            Then I should see "Add backend" within 5 seconds                               
