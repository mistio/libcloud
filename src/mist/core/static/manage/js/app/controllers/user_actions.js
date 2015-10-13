define('app/controllers/user_actions', [],
    //
    //  User Actions Controller
    //
    //  @returns Class
    //
    function () {

        'use strict';

        return Ember.Object.extend({

            //
            //  Properties
            //

            view: null,
            users: null,
            callback: null,
            additionalDays: null,
            enterprisePrice: null,
            enterpriseMachinesLimit: null,
            hasEnterprise: null,

            enterprisePlanFormReady: null,
            extendPlanFormReady: null,


            //
            //  Methods
            //

            open: function (users, callback) {
                this.view.open();
                this.clear();

                this.set('callback', callback);
                this.set('users', users instanceof Array ? users : [users]);
            },

            close: function () {
                this.view.close();
                this.clear();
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
                if (this.extendPlanFormReady) {
                    var days = this.additionalDays;
                    this.users.forEach(function (user) {
                        Mist.usersController.extendPlan(user, days);
                    });
                }
            },

            assignEnterprise: function () {
                if (this.enterprisePlanFormReady) {
                    this.users.forEach(function (user) {
                        Mist.usersController.assignEnterprise(user,
                            this.enterprisePrice,
                            this.enterpriseMachinesLimit);
                    }, this);
                }
            },

            removeEnterprise: function () {
                this.users.forEach(function (user) {
                    Mist.usersController.removeEnterprise(user);
                }, this);
            },

            clear: function () {
                this.set('users', null)
                    .set('callback', null)
                    .set('additionalDays', null)
                    .set('enterprisePrice', null)
                    .set('enterpriseMachinesLimit', null);
            },


            //
            //  Observers
            //

            hasEnterpriseObserver: function () {
                this.set('hasEnterprise', this.users ? !this.users.findBy('hasEnterprise', false) : false);
            }.observes('users.@each.hasEnterprise'),

            enterprisePlanFormObserver: function () {
                this.set('enterprisePlanFormReady', this.enterprisePrice && this.enterpriseMachinesLimit);
            }.observes('enterprisePrice', 'enterpriseMachinesLimit'),

            extendPlanFormObserver: function () {
                console.log(!!this.additionalDays);
                this.set('extendPlanFormReady', !!this.additionalDays);
            }.observes('additionalDays')
        });
    }
);
