define('app/views/user_list', ['app/views/page', 'text!app/templates/user_list.html', 'ember'],
    //
    //  User List View
    //
    //  @returns Class
    //
    function (PageView, user_list_html) {

        'use strict';

        return PageView.extend({


            //
            //
            //  Properties
            //
            //


            baseUsers: [],
            renderedUsers: [],
            template: Ember.Handlebars.compile(user_list_html),


            //
            //
            //  Initialization
            //
            //


            load: function () {

                // Add event listeners
                Mist.userSearchController.on('onSearchEnd', this, 'updateBaseUsers');
                Mist.usersController.on('onUserListChange', this, 'updateBaseUsers');
                Mist.usersController.on('onSelectedUsersChange', this, 'updateFooter');

                this.updateBaseUsers();

            }.on('didInsertElement'),


            unload: function () {

                // Remove event listeners
                Mist.userSearchController.off('onSearchEnd', this, 'updateBaseUsers');
                Mist.usersController.off('onUserListChange', this, 'updateBaseUsers');
                Mist.usersController.off('onSelectedUsersChange', this, 'updateFooter');

            }.on('willDestroyElement'),


            //
            //
            //  Methods
            //
            //


            updateRenderedUsers: function () {
                this.set('renderedUsers', this.baseUsers.slice(0, 25));
            },


            updateBaseUsers: function () {
                var results = Mist.userSearchController.searchResults;

                if (Mist.userSearchController.searchTerm && results && results.length)
                    this.set('baseUsers', results);
                else
                    this.set('baseUsers', Mist.usersController.content);

                this.updateRenderedUsers();
            },


            updateFooter: function () {
                if (Mist.usersController.selectedUsers.length)
                    $('#user-list-page .ui-footer').slideDown();
                else
                    $('#user-list-page .ui-footer').slideUp();
            },


            //
            //
            //  Actions
            //
            //


            actions: {


                deleteClicked: function () {

                    var userMails = Mist.arrayToListString(Mist.usersController.selectedUsers, 'id');
                    Mist.confirmationController.setUp('Delete users',
                        'Are you sure you want to delete these users : ' + userMails + ' ?', function () {
                            Mist.usersController.selectedUsers.forEach(function (user) {
                                Mist.usersController.deleteUser(user.id);
                            });
                        }
                    );
                },


                actionsClicked: function () {
                    Mist.userActionsController.open(Mist.usersController.selectedUsers);
                }
            },


            //
            //
            //  Observers
            //
            //


            isSearchingObserver: function () {
                if (Mist.userSearchController.isSearching)
                    $('.progress-bar').show();
                else
                    $('.progress-bar').hide();
            }.observes('Mist.userSearchController.isSearching'),


            searchProgressObserver: function () {
                $('#progress-bar').val(Mist.userSearchController.searchProgress);
                $('#progress-bar').slider('refresh');
            }.observes('Mist.userSearchController.searchProgress'),


            maxSearchProgressObserver: function () {
                $('#progress-bar').attr('max', Mist.userSearchController.maxSearchProgress);
                $('#progress-bar').slider('refresh');
            }.observes('Mist.userSearchController.maxSearchProgress')
        });
    }
);
