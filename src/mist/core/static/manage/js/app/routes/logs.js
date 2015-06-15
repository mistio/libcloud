define('app/routes/logs', ['app/routes/base'],
    //
    //  Logs Route
    //
    //  @returns Class
    //
    function (BaseRoute) {

        'use strict';

        return App.LogsRoute = BaseRoute.extend({
            activate: function() {
                Ember.run.next(function() {
                    document.title = 'mist.io - logs';
                });
            },
            setupController: function() {
                warn('setup controller logs');
            }
        });
    }
);
