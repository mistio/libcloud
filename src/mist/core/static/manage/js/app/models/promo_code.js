define('app/models/promo_code', ['ember'],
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
            users: null,
            maxUsers: null,
            discount: null,
            duration: null,
            expiration: null,
            durationUnit: null
        });
    }
);
