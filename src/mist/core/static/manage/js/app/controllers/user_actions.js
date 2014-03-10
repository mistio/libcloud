define('app/controllers/user_actions', ['ember'],
    /**
     *  User Actions Controller
     *
     *  @returns Class
     */
    function() {
        return Ember.Object.extend({

            users: null,
            callback: null,
            additionalDays: null,

            open: function(users, callback) {
                this._clear();
                this.set('callback', callback);
                this.set('users', users instanceof Array ? users : [users] );
                $('#user-actions-popup').popup('open');
            },


            close: function () {
                this._clear();
                $('#user-actions-popup').popup('close');
            },


            grantAdmin: function () {
                this.users.forEach(function(user) {
                    Mist.usersController.changeUserRole(user, '1');
                });
            },


            revokeAdmin: function() {
                this.users.forEach(function(user) {
                    Mist.usersController.changeUserRole(user, '0');
                });
            },


            makePending: function() {
                this.users.forEach(function(user) {
                    Mist.usersController.changeUserStatus(user, 'pending');
                });
            },


            makeConfirmed: function() {
                this.users.forEach(function(user) {
                    Mist.usersController.changeUserStatus(user, 'confirmed');
                });
            },


            assignPromo: function(promo) {
                this.users.forEach(function(user) {
                    Mist.usersController.assignPromo(user, promo);
                });
            },


            extendPlan: function() {
                var days = this.additionalDays;
                this.users.forEach(function(user) {
                    Mist.usersController.extendPlan(user, days);
                });
            },

            _clear: function () {
                this.set('users', null)
                    .set('callback', null)
                    .set('additionalDays', null);

                $('#extend-plan-bundle').hide();
                $('#select-promo-code').hide();
            }
        });
    }
);
