define('app/views/user', ['app/views/page', 'text!app/templates/user.html','ember'],
    /**
     *  User View
     *
     *  @returns Class
     */
    function(PageView, user_html) {
        return PageView.extend({

            /**
             *  Properties
             */

            user: null,
            template: Ember.Handlebars.compile(user_html),

            /**
             *
             *  Initialization
             *
             */

            load: function () {

                // Add event listeners
                Mist.usersController.on('onUserListChange', this, 'updateModel');

                this.updateModel();

            }.on('didInsertElement'),


            unload: function () {

                // Remove event listeners
                Mist.usersController.off('onUserListChange', this, 'updateModel');

            }.on('willDestroyElement'),


            /**
             *
             *  Methods
             *
             */

            updateModel: function () {

                // Check if user has requested a specific user
                // through the address bar and retrieve it
                var user = Mist.usersController.getRequestedUser();
                if (user)
                    this.get('controller').set('model', user);

                // Get a reference of user model
                this.set('user', this.get('controller').get('model'));
            },


            actions: {

                suClicked: function() {
                    window.location = '/su?email=' + this.user.email;
                }
            },


            /**
             *
             *  Observers
             *
             */

            modelObserver: function () {
                Ember.run.once(this, 'updateModel');
            }.observes('controller.model'),
        });
    }
);
