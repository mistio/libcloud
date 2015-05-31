define('app/routes/user', ['app/routes/base'],
    //
    //  User Route
    //
    //  @returns Class
    //
    function (BaseRoute) {

        'use strict';

        return App.UserRoute = BaseRoute.extend({
            activate: function() {
                Ember.run.next(function() {
                    document.title = 'mist.io - ' + Mist.getUserIdByUrl();
                });
            },
            redirect: function() {
                Mist.usersController.set('userRequest', Mist.getUserIdByUrl());
            },
            model: function() {
                if (Mist.usersController.loading)
                    return {id: ''};
                return Mist.usersController.getUser(Mist.getUserIdByUrl());
            }
        });
    }
);
