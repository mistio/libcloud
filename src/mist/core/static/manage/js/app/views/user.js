define('app/views/user', ['app/views/page'],
    //
    //  User View
    //
    //  @returns Class
    //
    function (PageView) {

        'use strict';

        return App.UserView = PageView.extend({

            //
            //  Properties
            //

            user: null,
            name: Ember.computed('user', function() {
                return this.get('user.first_name') && this.get('user.last_name') ? this.get('user.first_name') + ' ' + this.get('user.last_name') : this.get('user.email');
            }),


            //
            //  Initialization
            //

            load: function (user) {
                // Set userRequest in controller
                Mist.usersController.set('userRequest', Mist.getUserIdByUrl());

                // Set logs list initial search term current user's email
                Ember.run.later(this, function () {
                    $('#log-filter').val(this.get('user').get('email')).trigger('change');
                }, 500);

                // Add event listeners
                Mist.usersController.on('onUserListChange', this, 'updateModel');
                Ember.run.next(this, function(){
                    this.updateModel();
                })
            }.on('didInsertElement'),


            unload: function () {
                // Remove event listeners
                Mist.usersController.set('userRequest', null);
                Mist.usersController.off('onUserListChange', this, 'updateModel');

            }.on('willDestroyElement'),


            //
            //  Methods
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


            //
            //  Actions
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
                    var text = 'Are you sure you want to delete this user: "' + userId + '" ?';

                    Mist.confirmationController.open(text, 'Delete user', function (didConfirm) {
                        if (didConfirm)
                            Mist.usersController.deleteUser(userId, function (success) {
                                if (success)
                                    Mist.__container__.lookup('router:main').transitionTo('users');
                            });
                    });
                },

                logsClicked: function () {
                    Mist.__container__.lookup('router:main').transitionTo('logs');
                    Ember.run.later(this, function () {
                        $('#log-filter').val(this.get('user').get('email')).trigger('change');
                    }, 500);
                }
            },


            //
            //  Observers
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
