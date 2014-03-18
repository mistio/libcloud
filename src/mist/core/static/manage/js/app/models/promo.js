define('app/models/promo', ['ember'],
    //
    //  Promo Model
    //
    //  @returns Class
    //
    function() {

        'use strict';

        return Ember.Object.extend({


            //
            //
            //  Properties
            //
            //


            plans: null,
            title: null,
            users: null,
            maxUsers: null,
            discount: null,
            duration: null,
            expiration: null,
            urlToken: null,


            //
            //
            //  Initialization
            //
            //


            load: function() {
                this.set('id', this.title);
            }.on('init')
        });
    }
);
