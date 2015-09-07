@shell
Feature: Shell

    Background:
      Given Test user is added
      Given I am logged in to mist.core
      Given "EC2" backend added

    Scenario: Create Machine For Shell tests
      Then Images counter should be greater than 0 within 80 seconds
      When I click the button "Machines"
      When I click the button "Machines"
      And I wait for 1000 seconds

#        When I click the button "Add backend"
#        And I wait for 1 seconds
#        And I click the button "Select provider"
#        And I wait for 1 seconds
#        And I click the button "EC2 AP NORTHEAST"
#        And I wait for 1 seconds
#        And I use my "EC2" credentials
#        And I wait for 1 seconds
#        And I click the button "Add"
#        And I wait for 1 seconds
#            Then I should see the "EC2 AP NORTHEAST" Backend added within 30 seconds
#
#        When I visit mist.io
#        And I click the button "Machines"
#        And I click the button "Create"
#        And I type "shell_tester" as machine name
#        And I wait for 1 seconds
#        And I click the button "Select Provider"
#        And I wait for 1 seconds
#        And I click the "EC2 AP NORTHEAST" button within "create-machine-panel" panel
#        And I wait for 1 seconds
#        And I click the button "Select Image"
#        And I wait for 1 seconds
#        And I click the link with text that contains "Amazon Linux"
#        And I wait for 1 seconds
#        And I click the button "Select Size"
#        And I wait for 1 seconds
#        And I click the link with text that contains "Micro Instance"
#        And I wait for 1 seconds
#        And I click the button "Select Location"
#        And I wait for 1 seconds
#        And I click the "ap-northeast-1a" button within "create-machine-panel" panel
#        And I wait for 1 seconds
#        And I click the button "Select Key"
#        And I wait for 1 seconds
#        And I click the button "Add Key"
#        And I type "shell_tester" as key name
#        And I wait for 2 seconds
#        And I click the button "Generate"
#        And I wait for 5 seconds
#        And I click the button "Add"
#        And I wait for 2 seconds
#        And I click the button "Launch!"
#        And I wait for 2 seconds
#            Then "shell_tester" state should be "pending" within 60 seconds
#        When I wait for 10 seconds
#            Then "shell_tester" state should be "running" within 400 seconds
#        When I wait for 30 seconds
#            Then "shell_tester" should be probed within 400 seconds
#        When I wait for 1 seconds
#
#        When I click the button "shell_tester" machine
#        And I wait for 2 seconds
#        And I click the button "Shell"
#        And I type the "who" shell command
#        And I wait for 1 seconds
#            Then I should see the "who" result in shell output
#        When I wait for 2 seconds
#        And I type the "w" shell command
#        And I wait for 1 seconds
#            Then I should see the "w" result in shell output
#            Then I should see the "who" result in shell output