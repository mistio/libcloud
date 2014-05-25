define('app/controllers/promo_create', ['ember'],
    //
    //  Promo Create Controller
    //
    //  @returns Class
    //
    function () {

        'use strict';

        return Ember.Object.extend({


            //
            //
            //  Properties
            //
            //


            view: null,
            newPromo: null,


            //
            //
            //  Methods
            //
            //


            open: function () {
                this.view.open();
                this.clear();
            },


            close: function () {
                this.view.close();
                this.clear();
            },


            create: function () {
                var that = this;
                Mist.promosController.createPromo(this.newPromo, function (success) {
                    if (success) that.close();
                });
            },


            clear: function () {

                this.set('newPromo', {
                    title: null,
                    plans: null,
                    maxUsers: null,
                    discount: null,
                    duration: null,
                    useStripe: true,
                    sendToPurchase: false,
                    expiration: {
                        day: null,
                        month: null,
                        year: null,
                    },
                    hasBasic: null,
                    hasStartup: null
                });

                this.view.refreshCheckboxes();
            },


            //
            //
            //  Observers
            //
            //


            newPromoPlansObserver: function () {

                var plans = [];

                if (this.newPromo.hasBasic)
                    plans.push('Basic');

                if (this.newPromo.hasStartup)
                    plans.push('Startup');

                this.set('newPromo.plans', plans.length ? plans : null);

            }.observes('newPromo.hasBasic', 'newPromo.hasStartup')
        });
    }
);
