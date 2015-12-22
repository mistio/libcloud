@clouds
Feature: Add second-tier clouds

  Background:
    Given Test user is added

  Scenario Outline:
    Given I am logged in to mist.core
    When I click the button "Add cloud"
    Then I expect for "new-cloud-provider" panel to appear within max 4 seconds
    And I select "<provider>" from "new-cloud-provider" drop down
    And I expect for "new-cloud-provider" panel to disappear within max 4 seconds
    Then I expect for "cloud-add-fields" to be visible within max 4 seconds
    And I wait for 1 seconds
    When I use my "<credentials>" credentials
    And I click the button "Add"
    Then the "<provider>" cloud should be added within 60 seconds

    Examples: Providers
    | provider              | credentials  |
    | Azure                 | AZURE        |
#    | DigitalOcean          | DIGITALOCEAN |
#    | GCE                   | GCE          |
    | Linode                | LINODE       |
#    | NephoScale            | NEPHOSCALE   |
#    | Rackspace             | RACKSPACE    |
#    | SoftLayer             | SOFTLAYER    |
    | EC2                   | EC2          |
