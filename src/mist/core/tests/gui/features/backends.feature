@backends
Feature: Add second-tier backends

  Background:
    Given backends credentials
    Given Test user is added
    Given I am logged in to mist.io

  @all-backends
  Scenario Outline:
    When I visit mist.io
    When I click the "Add backend" button
    And I wait for 5 seconds
    And I click the button that contains "Select provider"
    And I click the "<provider>" button
    And I use my "<credentials>" credentials
    And I wait for 1 seconds
    And I click the "Add" button
    Then the "<provider>" backend should be added within 30 seconds

    Examples: Providers
    | provider             | credentials  |
    | DigitalOcean         | DIGITALOCEAN |
    | Linode               | LINODE       |
    | Rackspace DFW        | RACKSPACE    |
    | SoftLayer            | SOFTLAYER    |
    | NephoScale           | NEPHOSCALE   |
    | Docker               | DOCKER       |
    | HP Helion Cloud - US East     | HP           |
