@backends
Feature: Add second-tier backends

  Background:
    Given Test user is added
    Given I am logged in to mist.core

  @all-backends
  Scenario Outline:
    When I click the button "Add cloud"
    And I click the button "Select provider"
    And I click the button "<provider>"
    And I wait for 1 seconds
    And I use my "<credentials>" credentials
    And I click the button "Add"
    Then the "<provider>" backend should be added within 50 seconds

    Examples: Providers
    | provider              | credentials  |
    | Azure                 | AZURE        |
    | DigitalOcean          | DIGITALOCEAN |
    | Google Compute Engine | GCE          |
    | HP Helion Cloud       | HP           |
    | Linode                | LINODE       |
    | NephoScale            | NEPHOSCALE   |
    | Rackspace             | RACKSPACE    |
    | SoftLayer             | SOFTLAYER    |
    | EC2                   | EC2          |
    | VMware vCloud         | VMWARE       |
#    | Docker                | DOCKER       |
#    | OpenStack             | OPENSTACK    |
