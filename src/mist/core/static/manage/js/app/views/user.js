define('app/views/user', ['app/views/page', 'text!app/templates/user.html', 'ember'],
    //
    //  User View
    //
    //  @returns Class
    //
    function (PageView, user_html) {

        'use strict';

        return PageView.extend({


            //
            //
            //  Properties
            //
            //


            user: null,
            template: Ember.Handlebars.compile(user_html),


            //
            //
            //  Initialization
            //
            //


            load: function () {

                // Add event listeners
                Mist.usersController.on('onUserListChange', this, 'updateModel');

                this.updateModel();
                this.updateButtons();

            }.on('didInsertElement'),


            unload: function () {

                // Remove event listeners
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

                if (this.user.email) {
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

                    Mist.confirmationController.set('title', 'Delete user');
                    Mist.confirmationController.set('text', 'Are you sure you want to delete "' + userId +
                        '" ?');
                    Mist.confirmationController.set('callback', function () {
                        Mist.usersController.deleteUser(userId, function (success) {
                            if (success) Mist.Router.router.transitionTo('users');
                        });
                    });
                    Mist.confirmationController.show();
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
