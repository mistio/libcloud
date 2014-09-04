define('app/models/user', ['ember'],
    //
    //  User model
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


            _id: null,
            role: null,
            plan: null,
            plans: null,
            email: null,
            status: null,
            backends: null,
            keypairs: null,
            feedback: null,
            password: null,
            last_name: null,
            first_name: null,
            last_login: null,
            planAction: null,
            activation_key: null,
            activation_date: null,
            invitation_date: null,
            registration_date: null,
            invitation_accepted: null,
            total_machine_count: null,
            hasEnterprise: null,


            //
            //
            //  Computed Properties
            //
            //


            lastLoginDate: function () {
                return this.last_login ? Mist.prettyDate(this.last_login) : 'never';
            }.property('activation_date'),


            activationDate: function () {
                return this.activation_date ? Mist.prettyDate(this.activation_date) : 'not activated';
            }.property('activation_date'),


            invitationDate: function () {
                return this.invitation_date ? Mist.prettyDate(this.invitation_date) : false;
            }.property('invitation_date'),


            invitationAcceptedDate: function () {
                return this.invitation_accepted ? Mist.prettyDate(this.invitation_accepted) : false;
            }.property('invitation_accepted'),


            registrationDate: function () {
                return this.registration_date ? Mist.prettyDate(this.registration_date) : 'not activated';
            }.property('activation_date'),


            isAdmin: function () {
                return this.role == 'Admin';
            },


            isConfirmed: function () {
                return this.status == 'confirmed';
            },


            //
            //
            //  Initialization
            //
            //


            load: function () {
                this.set('hasEnterprise',
                    !!Object.keys(this.enterprise_plan).length);

                if (this.plans) {
                    this.plans.forEach(function (plan) {
                        plan.time = Mist.prettyDate(plan.time);
                        plan.planAction = plan.action;
                    });
                }
            }.on('init')
        });
    }
);
