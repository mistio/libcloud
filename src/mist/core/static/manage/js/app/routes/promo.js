define('app/routes/promo', ['app/routes/base'],
    //
    //  Promo Route
    //
    //  @returns Class
    //
    function (BaseRoute) {

        'use strict';

        return App.PromoRoute = BaseRoute.extend({
            activate: function() {
                Ember.run.next(function() {
                    document.title = 'mist.io - ' + Mist.getPromoIdByUrl();
                });
            },
            redirect: function() {
                Mist.promosController.set('promoRequest', Mist.getPromoIdByUrl());
            },
            model: function() {
                if (Mist.promosController.loading) {
                    return {title: ''};
                }
                return Mist.promosController.getPromo(Mist.getPromoIdByUrl());
            }
        });
    }
);
