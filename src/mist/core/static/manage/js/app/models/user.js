define('app/models/user', ['ember'],
    /**
     * User model
     *
     * @returns Class
     */
    function() {
        return Ember.Object.extend({
            _id: null,
            email: null,
            password: null,
            activation_date: null,
            activation_key: null,
            status: null,
            backends: null,
            keypairs: null
        });
    }
);