define('app/routes/users', ['app/routes/base'],
    //
    //  Users Route
    //
    //  @returns Class
    //
    function (BaseRoute) {

        'use strict';

        return App.UsersRoute = BaseRoute.extend({
            activate: function() {
                Ember.run.next(function() {
                    document.title = 'mist.io - users';
                });
            },
            exit: function() {
                Mist.usersController.model.forEach(function(user) {
                    user.set('selected', false);
                });
            },
            setupController: function() {
                warn('setup controller users');
            }
        });
    }
);
