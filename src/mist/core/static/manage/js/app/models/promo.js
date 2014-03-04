define('app/models/promo', ['ember'],
    /**
     * Promo Code Model
     *
     * @returns Class
     */
    function() {
        return Ember.Object.extend({

            PLANS: { basic:'Basic', startup: 'Startup', enterprise: 'Enterprise'},

            plans: null,
            title: null,
            users: null,
            maxUsers: null,
            discount: null,
            duration: null,
            expiration: null,
            urlToken: null,


            load: function() {
                this.set('id', this.title);
            }.on('init')
        });
    }
);
