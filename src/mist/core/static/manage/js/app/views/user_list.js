define('app/views/user_list', ['app/views/controlled'],
    //
    //  User List View
    //
    //  @returns Class
    //
    function (ControlledComponent) {

        'use strict';

        return App.UserListComponent = ControlledComponent.extend({

            //
            //  Properties
            //

            layoutName: 'user_list',
            baseUsers: [],
            renderedUsers: [],
            renderingMoreUsers: null,
            controllerName: 'usersController',


            //
            //  Initialization
            //

            load: function () {
                Ember.run.next(this ,function() {
                    warn('load user list view');
                    // Add event listeners
                    Mist.userSearchController.on('onSearchEnd', this, 'updateBaseUsers');
                    Mist.usersController.on('onUserListChange', this, 'updateBaseUsers');
                    Mist.usersController.on('onSelectedUsersChange', this, 'updateFooter');

                    this.handlePageScroll();
                    this.updateBaseUsers();
                    warn('updated base users', this.get('renderedUsers'));
                });
            }.on('didInsertElement'),

            unload: function () {
                // Remove event listeners
                Mist.userSearchController.off('onSearchEnd', this, 'updateBaseUsers');
                Mist.usersController.off('onUserListChange', this, 'updateBaseUsers');
                Mist.usersController.off('onSelectedUsersChange', this, 'updateFooter');
                $(window).off('scroll');
            }.on('willDestroyElement'),


            //
            //  Methods
            //

            updateRenderedUsers: function () {
                this.set('renderedUsers', this.baseUsers.slice(0, 25));
                warn('updated rendered users', this.get('renderedUsers'));
            },

            updateBaseUsers: function () {
                if (Mist.userSearchController.searchTerm)
                    this.set('baseUsers', Mist.userSearchController.searchResults);
                else
                    this.set('baseUsers', Mist.usersController.model);

                this.updateRenderedUsers();
            },

            updateFooter: function () {
                if (Mist.usersController.selectedUsers.length)
                    $('#user-list-page .ui-footer').slideDown();
                else
                    $('#user-list-page .ui-footer').slideUp();
            },

            renderMoreUsers: function () {
                if (this.renderedUsers.length == this.baseUsers.length)
                    return;

                this.set('renderingMoreUsers', true);
                this.renderedUsers.addObjects(
                    this.baseUsers.slice(this.renderedUsers.length,
                        this.renderedUsers.length + 25
                    )
                );
                Ember.run.next(this, function () {
                    this.set('renderingMoreUsers', false);
                });
            },

            handlePageScroll: function () {
                var that = this;
                Ember.run.later(function () {
                    $(window).on('scroll', function () {
                        if (Mist.isScrolledToBottom())
                            that.renderMoreUsers();
                    });
                }, 500);
            },


            //
            //  Actions
            //

            actions: {
                clearClicked: function() {
                    Mist.userSearchController.clearSearch();
                },

                deleteClicked: function () {
                    var userMails = Mist.arrayToListString(Mist.usersController.selectedUsers, 'id');
                    var text = 'Are you sure you want to delete ' + (Mist.usersController.selectedUsers.length > 1 ? 'these users: ' : 'this user: ') + userMails + ' ?';

                    Mist.confirmationController.open(text, 'Delete users', function (didConfirm) {
                        if (didConfirm)
                            Mist.usersController.selectedUsers.forEach(function (user) {
                                Mist.usersController.deleteUser(user.id);
                            });
                    });
                },

                actionsClicked: function () {
                    Mist.userActionsController.open(Mist.usersController.selectedUsers);
                }
            }
        });
    }
);
