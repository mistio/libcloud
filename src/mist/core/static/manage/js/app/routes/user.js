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
                    warn('user activate');
                    document.title = 'mist.io - ' + Mist.getUserIdByUrl();
                    Mist.usersController.set('userRequest', Mist.getUserIdByUrl());
                });
            },
            redirect: function() {
                warn('redirect');
                Mist.usersController.set('userRequest', Mist.getUserIdByUrl());
            },
            model: function() {
                if (Mist.usersController.loading)
                    return {id: ''};
                return Mist.usersController.getUser(Mist.getUserIdByUrl());
            },
            setupController: function(controller) {
                warn('setup controller user');
                this.container.lookup('view:user');
                Ember.run.next(function(){
                    warn(Mist.getUserIdByUrl());
                    Mist.usersController.set('userRequest', Mist.getUserIdByUrl());
                });
            }
        });
    }
);
