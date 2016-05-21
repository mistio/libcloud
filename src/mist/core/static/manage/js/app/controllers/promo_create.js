define('app/controllers/promo_create', [],
    //
    //  Promo Create Controller
    //
    //  @returns Class
    //
    function () {

        'use strict';

        return Ember.Object.extend({

            //
            //  Properties
            //

            view: null,
            newPromo: null,
            formReady: null,


            //
            //  Methods
            //

            open: function () {
                this.clear();
                this.updateFormReady();
                this.view.open();                
            },

            close: function () {
                this.view.close();
                this.clear();
            },

            create: function () {
                if (this.formReady) {
                    var that = this;
                    Mist.promosController.createPromo(this.newPromo, function (success) {
                        if (success) that.close();
                    });
                }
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
                    hasStartup: null,
                    hasSmall: null,
                    hasMedium: null,
                    hasLarge: null
                });
                this.view.clear();
            },

            updateFormReady: function() {
                var formReady = false;
                if (this.newPromo.title &&
                    this.newPromo.plans &&
                    this.newPromo.maxUsers &&
                    this.newPromo.discount &&
                    this.newPromo.duration &&
                    this.newPromo.expiration.day &&
                    this.newPromo.expiration.month &&
                    this.newPromo.expiration.year &&
                    (this.newPromo.hasBasic || this.newPromo.hasStartup || this.newPromo.hasSmall || this.newPromo.hasMedium || this.newPromo.hasLarge) ) {
                    formReady = true;

                    if (formReady && Mist.promosController.creatingPromo) {
                        formReady = false;
                    }
                }
                this.set('formReady', formReady);
            },

            changePromoDiscount: function(discount) {
                this.set('newPromo.discount', discount);
            },

            changePromoExpirationYear: function(year) {
                this.set('newPromo.expiration.year', year);
            },

            changePromoExpirationMonth: function(month) {
                this.set('newPromo.expiration.month', month);
            },

            changePromoExpirationDay: function(day) {
                this.set('newPromo.expiration.day', day);
            },


            //
            //  Observers
            //

            newPromoPlansObserver: function () {
                var plans = [];

                if (this.newPromo.hasBasic)
                    plans.push('Basic');

                if (this.newPromo.hasStartup)
                    plans.push('Startup');

                if (this.newPromo.hasSmall)
                    plans.push('Small');

                if (this.newPromo.hasMedium)
                    plans.push('Medium');

                if (this.newPromo.hasLarge)
                    plans.push('Large');

                this.set('newPromo.plans', plans.length ? plans : null);

            }.observes('newPromo.hasBasic', 'newPromo.hasStartup', 'newPromo.hasSmall', 'newPromo.hasMedium', 'newPromo.hasLarge'),


            formObserver: function () {
                Ember.run.once(this, 'updateFormReady');
            }.observes('newPromo.title',
                    'newPromo.plans',
                    'newPromo.maxUsers',
                    'newPromo.discount',
                    'newPromo.duration',
                    'newPromo.expiration.day',
                    'newPromo.expiration.month',
                    'newPromo.expiration.year',
                    'newPromo.hasBasic',
                    'newPromo.hasStartup',
                    'newPromo.hasSmall',
                    'newPromo.hasMedium',
                    'newPromo.hasLarge')
        });
    }
);
