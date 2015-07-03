define('app/views/user', ['app/views/page'],
    //
    //  User View
    //
    //  @returns Class
    //
    function (PageView) {

        'use strict';

        return PageView.extend({


            //
            //
            //  Properties
            //
            //


            user: null,


            //
            //
            //  Initialization
            //
            //


            load: function (user) {
                // Set userRequest in controller
                Mist.usersController.set('userRequest', Mist.getUserIdByUrl());

                // Add event listeners
                Mist.usersController.on('onUserListChange', this, 'updateModel');

                this.updateModel();
                this.updateButtons();
            }.on('didInsertElement'),


            unload: function () {

                // Remove event listeners
                Mist.usersController.set('userRequest', null);
                Mist.usersController.off('onUserListChange', this, 'updateModel');

            }.on('willDestroyElement'),


            //
            //
            //  Methods
            //
            //


            updateModel: function () {
                // Check there is a requested user
                // through the address bar and retrieve it
                var user = Mist.usersController.getRequestedUser();
                if (user)
                    this.get('controller').set('model', user);

                // Get a reference of user model
                this.set('user', this.get('controller').get('model'));
            },


            updateButtons: function () {
                if (this.user.id) {
                    $('#user-page .ui-footer a').removeClass('ui-state-disabled');
                    $('#user-page .ui-btn-right').removeClass('ui-state-disabled');
                } else {
                    $('#user-page .ui-footer a').addClass('ui-state-disabled');
                    $('#user-page .ui-btn-right').addClass('ui-state-disabled');
                }
            },


            //
            //
            //  Actions
            //
            //


            actions: {

                suClicked: function () {
                    window.location = '/su?email=' + this.user.email;
                },


                actionsClicked: function () {
                    Mist.userActionsController.open(this.user);
                },


                deleteClicked: function () {


                    var userId = this.user.id;
                    var text = 'Are you sure you want to delete "' + userId + '" ?';

                    Mist.confirmationController.open(text, 'Delete user', function (didConfirm) {
                        if (didConfirm)
                            Mist.usersController.deleteUser(userId, function (success) {
                                if (success)
                                    Mist.Router.router.transitionTo('users');
                            });
                    });
                },


                logsClicked: function () {
                    Mist.Router.router.transitionTo('logs');
                    Ember.run.later(this, function () {
                        $('#log-filter').val(this.get('user').get('email')).trigger('change');
                    }, 500);
                }
            },


            //
            //
            //  Observers
            //
            //


            userObserver: function () {
                Ember.run.once(this, 'updateButtons');
            }.observes('user'),


            modelObserver: function () {
                Ember.run.once(this, 'updateModel');
            }.observes('controller.model')
        });
    }
);
