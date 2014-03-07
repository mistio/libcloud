define('app/models/user', ['ember'],
    /**
     * User model
     *
     * @returns Class
     */
    function() {
        return Ember.Object.extend({
            _id: null,
            first_name: null,
            last_name: null,
            feedback: null,
            email: null,
            password: null,
            total_machine_count: null,
            activation_date: null,
            activation_key: null,
            invitation_date: null,
            last_login: null,
            invitation_accepted: null,
            registration_date: null,
            status: null,
            plan: null,
            plans: null,
            backends: null,
            keypairs: null,
            role: null,

            lastLoginDate: function() {
                return this.last_login ? this.prettyDate(this.last_login) : 'never';
            }.property('activation_date'),

            activationDate: function() {
                return this.activation_date ? this.prettyDate(this.activation_date) : 'not activated';
            }.property('activation_date'),

            invitationDate: function() {
                return this.invitation_date ? this.prettyDate(this.invitation_date) : false;
            }.property('invitation_date'),

            invitationAcceptedDate: function() {
                return this.invitation_accepted ? this.prettyDate(this.invitation_accepted) : false;
            }.property('invitation_accepted'),

            registrationDate: function() {
                return this.registration_date ? this.prettyDate(this.registration_date) : 'not activated';
            }.property('activation_date'),

            isAdmin: function(){
                return this.role == 'Admin';
            },

            isConfirmed: function(){
                return this.status == 'confirmed';
            },

            assign_promo_code: function(promo_code) {

            },

            prettyDate: function(date) {
                var prt_date = new Date(date*1000);
                return prt_date.getDate() + '/' + (prt_date.getMonth() +1)+ '/' + prt_date.getFullYear();
            }
        });
    }
);
