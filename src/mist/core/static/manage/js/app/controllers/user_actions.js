define('app/controllers/user_actions', ['ember'],
    //
    //  User Actions Controller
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


            users: null,
            callback: null,
            additionalDays: null,


            //
            //
            //  Methods
            //
            //


            open: function (users, callback) {
                this.clear();
                this.set('callback', callback);
                this.set('users', users instanceof Array ? users : [users]);
                $('#user-actions-popup').popup('open');
            },


            close: function () {
                this.clear();
                $('#user-actions-popup').popup('close');
            },


            grantAdmin: function () {
                this.users.forEach(function (user) {
                    Mist.usersController.changeUserRole(user, '1');
                });
            },


            revokeAdmin: function () {
                this.users.forEach(function (user) {
                    Mist.usersController.changeUserRole(user, '0');
                });
            },


            makePending: function () {
                this.users.forEach(function (user) {
                    Mist.usersController.changeUserStatus(user, 'pending');
                });
            },


            makeConfirmed: function () {
                this.users.forEach(function (user) {
                    Mist.usersController.changeUserStatus(user, 'confirmed');
                });
            },


            assignPromo: function (promo) {
                this.users.forEach(function (user) {
                    Mist.usersController.assignPromo(user, promo);
                });
            },


            extendPlan: function () {
                var days = this.additionalDays;
                this.users.forEach(function (user) {
                    Mist.usersController.extendPlan(user, days);
                });
            },

            clear: function () {
                this.set('users', null)
                    .set('callback', null)
                    .set('additionalDays', null);

                $('#extend-plan-bundle').hide();
                $('#select-promo-code').hide();
            }
        });
    }
);
