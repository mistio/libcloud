define('app/views/user_list', ['app/views/page', 'text!app/templates/user_list.html'],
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
            renderingMoreUsers: null,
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

                this.handlePageScroll();
                this.updateBaseUsers();

            }.on('didInsertElement'),


            unload: function () {

                // Remove event listeners
                Mist.userSearchController.off('onSearchEnd', this, 'updateBaseUsers');
                Mist.usersController.off('onUserListChange', this, 'updateBaseUsers');
                Mist.usersController.off('onSelectedUsersChange', this, 'updateFooter');
                $(window).off('scroll');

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

                if (Mist.userSearchController.searchTerm)
                    this.set('baseUsers', Mist.userSearchController.searchResults);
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
                    $(window).on('scroll', function (e) {
                        that.set('pageYOffset', window.pageYOffset);
                    });
                }, 500);
            },


            windowScrolled: function () {
                if (Mist.isScrolledToBottom()) {
                    this.renderMoreUsers();
                }
            },



            //
            //
            //  Actions
            //
            //


            actions: {


                deleteClicked: function () {

                    var userMails = Mist.arrayToListString(Mist.usersController.selectedUsers, 'id');
                    var text = 'Are you sure you want to delete these users: ' + userMails + ' ?';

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
            },


            //
            //
            //  Observers
            //
            //


            scrollObserver: function() {
                Ember.run.once(this, 'windowScrolled');
            }.observes('pageYOffset')
        });
    }
);
