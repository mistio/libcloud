define('app/routes/promos', ['app/routes/base'],
    //
    //  Promos Route
    //
    //  @returns Class
    //
    function (BaseRoute) {

        'use strict';

        return App.PromosRoute = BaseRoute.extend({
            activate: function() {
                Ember.run.next(function() {
                    document.title = 'mist.io - promos';
                });
            },
            exit: function() {
                Mist.promosController.model.forEach(function(promo){
                     promo.set('selected', false);
                });
            },
            setupController: function() {
                warn('setup controller promos');
            }
        });
    }
);
