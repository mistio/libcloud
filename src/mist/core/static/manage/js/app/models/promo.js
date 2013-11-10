define('app/models/promo', ['ember'],
    /**
     * Promo Code Model
     *
     * @returns Class
     */
    function() {
        return Ember.Object.extend({

            PLANS: { basic:'basic', startup: 'startup'},
            DURATION_UNITS: { day: 'day', month: 'month'},
            
            plan: null,
            title: null,
            users: null,
            maxUsers: null,
            discount: null,
            duration: null,
            expiration: null
        });
    }
);
