define('app/controllers/promo_create', ['app/models/promo', 'ember'],
    //
    //  Promo Create Controller
    //
    //  @returns Class
    //
    function (Promo) {

        'use strict';

        return Ember.Object.extend({


            //
            //
            //  Properties
            //
            //


            newPromo: {
                title: null,
                plans: null,
                maxUsers: null,
                discount: null,
                duration: null,
                urlToken: null,
                useStripe: null,
                expiration: null,
                sendToPurchase: null,
            },


            //
            //
            //  Methods
            //
            //


            open: function () {
                this.view.open();
                this.clear();
            },


            create: function (callback) {
                var that = this;
                Mist.promosController.createPromo(this.newPromo, function (success) {
                    if (success) that.close();
                    if (callback) callback(sucess);
                });
            },


            clear: function () {

                this.set('newPromoPlan', null)
                    .set('newPromoTitle', null)
                    .set('newPromoMaxUsers', null)
                    .set('newPromoDiscount', null)
                    .set('newPromoDuration', null)
                    .set('newPromoUseStripe', true)
                    .set('newPromoExpiration', null)
                    .set('newPromoSendToPurchase', false);

                var d = new Date();
                this.set('newPromoDay', d.getDate())
                    .set('newPromoMonth', d.getMonth() + 1)
                    .set('newPromoYear', d.getFullYear());

                this.set('newPromoHasBasic', false)
                    .set('newPromoHasStartup', false)
                    .set('newPromoHasEnterprise', false);

                this.set('creatingPromo', false);

                $('#stripe-toggle').val('Yes').slider('refresh');

                this.newPromoObserver();
            },


            close: function () {
                this.view.close();
                this.clear();
            },


            //
            //
            //  Observers
            //
            //


            discountObserver: function () {
                if (this.newPromoDiscount > 100)
                    this.set('newPromoDiscount', 100);
            }.observes('newPromoDiscount'),


            newPromoUseStripeObserver: function () {
                if (!this.newPromoUseStripe)
                    this.set('newPromoDiscount', 100);
            }.observes('newPromoUseStripe'),


            newPromoPlanObserver: function () {
                var newPromoPlans = [];

                if (this.newPromoHasBasic)
                    newPromoPlans.push('Basic');

                if (this.newPromoHasStartup)
                    newPromoPlans.push('Startup');

                if (this.newPromoHasEnterprise)
                    newPromoPlans.push('Enterprise');

                this.set('newPromoPlans', newPromoPlans.length ? newPromoPlans : null);
            }.observes('newPromoHasBasic', 'newPromoHasStartup', 'newPromoHasEnterprise'),


            newPromoObserver: function () {
                var ready = false;
                if (this.newPromoTitle) {
                    this.set('newPromoTitle', this.newPromoTitle.replace(/ /g, ''));
                }
                if (this.newPromoPlans && this.newPromoTitle && this.newPromoMaxUsers && this.newPromoDiscount &&
                    this.newPromoDuration && this.newPromoExpiration) {
                    ready = true;
                }
                this.set('newPromoReady', ready);
            }.observes('newPromoPlans',
                'newPromoTitle',
                'newPromoMaxUsers',
                'newPromoDiscount',
                'newPromoDuration',
                'newPromoExpiration'),


            expirationObserver: function () {
                return;
                this.set('newPromo.expiration', {
                    day: day,
                    month: month,
                    year: year
                });

            }.observes('newPromoDay', 'newPromoMonth', 'newPromoYear')
        });
    }
);
