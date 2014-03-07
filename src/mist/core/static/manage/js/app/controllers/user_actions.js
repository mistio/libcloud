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

            open: function(users, callback) {
                this._clear();
                this.set('users', users instanceof Array ? users : [users] );
                this.set('callback', callback);
                $('#user-actions-popup').popup('open');
            },


            close: function () {
                this._clear();
                $('#user-actions-popup').popup('close');
            },


            grandAdmin: function () {
                this.users.forEach(function(user) {
                    Mist.usersController.changeUserRole(user, 1);
                });
            },


            revokeAdmin: function() {
                this.users.forEach(function(user) {
                    Mist.usersController.changeUserRole(user, 0);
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

            _clear: function () {
                this.set('users', null)
                    .set('callback', null);
            }
        });
    }
);
