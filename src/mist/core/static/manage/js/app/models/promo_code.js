define('app/models/promo_code', ['ember'],
    /**
     * Promo code model
     *
     * @returns Class
     */
    function() {
        return Ember.Object.extend({
            _id: null,
            code: null,
            machine_limit: null,
            expiration: null,
            duration: null,
            users: null
        });
    }
);
