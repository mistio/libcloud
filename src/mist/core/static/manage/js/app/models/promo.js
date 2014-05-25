define('app/models/promo', ['ember'],
    //
    //  Promo Model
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


            id: null,
            plans: null,
            title: null,
            users: null,
            isActive: null,
            maxUsers: null,
            discount: null,
            duration: null,
            urlToken: null,
            expiration: null,
            description: null,
            sendToPurchase: null,
            stripeCouponId: null,


            //
            //
            //  Initialization
            //
            //


            init: function () {
                this.set('id', this.title);
            }
        });
    }
);
