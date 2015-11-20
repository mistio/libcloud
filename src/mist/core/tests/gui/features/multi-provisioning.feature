@multi-provisioning
Feature: Test all possible Images and backends

#  Background:
#    Given Test user is added
#    Given I am logged in to mist.core

  Scenario: Test one provider and one image each time
#  Scenario Outline: Test one provider and one image each time
    Given I am logged in to mist.core
    Then I wait for the links in homepage to appear
    When I visit the Images page
    And I decide which provider and image I'm going to test
    When I focus on the "MP_MACHINE_TO_TEST" button
    And I click the button "MP_MACHINE_TO_TEST"
    Then I wait for 10 seconds
    And I add the machine to the db as successfuly tested









#    Then I wait for the links in homepage to appear
#    When I check if the "<provider>" provider is already added
#
#
#
#    When I click the button "Machines"
#    Then I expect for "machine-list-page" page to appear within max 2 seconds
#    And I click the button "Create Machine"
#    And I expect for "create-machine" panel to appear within max 4 seconds
#    When I fill in a "<name>" for specific machine name
#    And I click the "Select Provider" button inside the "Create Machine" panel
#
#     ####Then I expect for "create-machine-provider" to be clickable within max 5 seconds
#
#
#
#
#    And I click the "<provider>" button inside the "Create Machine" panel
#
#
#    And I click the "Select Image" button inside the "Create Machine" panel
#
#    ###Then I expect for "create-machine-image" to be clickable within max 5 seconds
#
#    Then I expect for buttons inside "create-machine" to be clickable within max 2 seconds
#    When I click the "<image>" button inside the "Create Machine" panel
#    And I click the "Select Size" button inside the "Create Machine" panel
#    And I click the "<size>" button inside the "Create Machine" panel
#
#    And I click the "<button_location>" button inside the "Create Machine" panel
#    And I click the "<location>" button inside the "Create Machine" panel
#
#    And I click the "Select Key" button inside the "Create Machine" panel
#    And I click the "Add Key" button inside the "Create Machine" panel
#    Then I expect for "key-add-popup" popup to appear within max 4 seconds
#    When I fill "<name>" as key name
#    And I click the "Generate" button inside the "Add key" popup
#    Then I expect for "key-generate-loader" loader to finish within max 20 seconds
#
#    When I click the "Add" button inside the "Add key" popup
#    Then I expect for "key-add-popup" popup to disappear within max 4 seconds
#
#    When I click the "Launch" button inside the "Create Machine" panel
#    Then I expect for "create-machine" panel to disappear within max 4 seconds
#
#    And I search for the "<name>" Machine
#    Then I should see the "<name>" machine added within 20 seconds
#
#
#
#
#    And I refresh the page for specific providers
#
#
#    Then "<name>" machine state should be "running" within 400 seconds
#
#
#   When I click the button "<name>"
#   Then I expect for "single-machine-page" page to appear within max 5 seconds
#   ###Given ssh key with name "MYTESTMONITOR" is added
#   ###   When I focus on the "Machines" button
#    Then I enable monitoring if it's not enabled
#    And I wait for the graphs to appear
#    When I focus on the "cpu" graph
#    When I focus on the "Add Graph" button
#    And I click the button "Add Graph"
#    Then I expect for "metric-add-popup" popup to appear within max 30 seconds
#    And I expect the metric buttons to appear within 30 seconds
#    When I click the "entropy" button inside the "Select Metric" popup
#    Then "entropy" graph should be added within 30 seconds
#    When I focus on the "entropy" graph
#    Then "entropy" graph should have value > 0 within 400 seconds
#    And I delete the "entropy" graph
#    And I wait for 3 seconds
#    And I click the button "Machines"
#
#
#    When I click the button "<name>"
#    Then I expect for "single-machine-page" page to appear within max 5 seconds
#    When I click the button "Actions"
#    Then I expect for "machine-power-popup-popup" popup to appear within max 4 seconds
#    When I click the button "Destroy"
#
#    Then I expect for "machine-power-popup-popup" popup to disappear within max 4 seconds
#
#    Then I expect for "dialog-popup" popup to appear within max 4 seconds
#    Then I expect for buttons inside "dialog-popup" to be clickable within max 8 seconds
#    And  I click the button "Yes"
#    Then I expect for "dialog-popup" popup to disappear within max 4 seconds
#
#
#    And I wait until "<name>" machine from "<provider>" provider to disappeared within 90 seconds
#
#
#    And I wait for 10 seconds
#
#    And I click the button "MACHINES"
#    Then I expect for "machine-list-page" page to appear within max 5 seconds
#    And I click the button "HOME"
#    Then I expect for "home-page" page to appear within max 5 seconds
#    And I check the "<boolean>" and decide to delete or not the "<credentials>" provider
#    And I wait for 10 seconds
#
#
#    Examples: Providers
#    | provider              | credentials  | name          |image                       | size            | button_location  | location    | boolean |
#   #| Azure                 | AZURE        | tmAzure       | Ubuntu Server 14.04 LTS    | ExtraSmall     | Select Location   | West Europe | true    |
#    | DigitalOcean          | DIGITALOCEAN | tmDigital     |Ubuntu 14.04 x32            | 512mb           | Select Location   | New York 1 | true    |
#    #| Linode                | LINODE       | tmLinode      |Ubuntu 14.04                | Linode 1024     | Select Location   | Dallas     | true    |
#    #|NephoScale             | NEPHOSCALE   |  tmnephoscale |Ubuntu Server 14.04 LTS    | CS05          | Select Location    | SJC-1       | true    |
#
#
#    #| SoftLayer             | SOFTLAYER    | tmSoftLayer  |Ubuntu Linux 14.04 LTS      | ram:1024        | Select Location   | Amsterdam     | true |
#    #| EC2                   | EC2         | tmEC2        | Ubuntu Server 14.04         | Micro Instance | Select Location   | ap-northeast-1a| true |
#    #| GCE                   | GCE          | tmGCE        |Ubuntu-1404                 | f1-micro        | Select Location  | europe-west1-b | true |
#
#
#
##| Rackspace             | RACKSPACE    | tmRackspace  |Ubuntu 14.04                | 512MB           | Default          | Default        | true |
##    | VMware vCloud         | VMWARE       |
##    | Indonesian Cloud      | INDONESIAN   |
##    | KVM (via libvirt)     | LIBVIRT      |
##    | OpenStack             | OPENSTACK    |
##    | Docker                | DOCKER       |
