@backends
Feature: Add second-tier backends

  Background:
    Given Test user is added
    Given I am logged in to mist.io

  @all-backends
  Scenario Outline:
    When I visit mist.io
    Then I wait for the mist.io splash page to load
    When I click the "Add cloud" button
    And I click the button that contains "Select provider"
    And I click the special "<provider>" button
    And I wait for 1 seconds
    And I use my "<credentials>" credentials
    And I click the "Add" button
    Then the "<provider>" backend should be added within 30 seconds

    Examples: Providers
    | provider              | credentials  |
    | Azure                 | AZURE        |
    | DigitalOcean          | DIGITALOCEAN |
#    | Google Compute Engine | GCE          |
    | HP Helion Cloud       | HP           |
    | Linode                | LINODE       |
    | NephoScale            | NEPHOSCALE   |
#    | OpenStack             | OPENSTACK    |
    | Rackspace             | RACKSPACE    |
    | SoftLayer             | SOFTLAYER    |
    | VMware vCloud         | VMWARE       |
#    | EC2                  | EC2          |
#    | Docker               | DOCKER       |
