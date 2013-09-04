define('app/views/user_change_status_dialog', [
    'text!app/templates/user_change_status_dialog.html',
    'ember'
    ],
    /**
     *
     * Machine page
     *
     * @returns Class
     */
    function(user_change_status_dialog_html) {
        return Ember.View.extend({
            tagName: false,

            grant_admin: function() {
                var users = this.getSelectedUsers();
                users.forEach(function(user){
                    user.update_user('',1);
                });
                window.history.go(-1);
            },

            promo_code: function() {
                var users = this.getSelectedUsers();
                users.forEach(function(user){
                    user.assign_promo_code('promo_code');
                });
            },

            remove_admin: function() {
                var users = this.getSelectedUsers();
                users.forEach(function(user){
                    user.update_user('',0);
                });
                window.history.go(-1);
            },

            make_pending: function() {
                var users = this.getSelectedUsers();
                users.forEach(function(user){
                    user.update_user('pending','');
                });
                window.history.go(-1);
            },

            make_confirmed: function() {
                var users = this.getSelectedUsers();
                users.forEach(function(user){
                    user.update_user('confirmed','');
                });
                window.history.go(-1);
            },

            getSelectedUsers: function(){
                var users = new Array();

                Mist.usersController.forEach(function(user){
                        if(user.selected){
                            users.push(user);
                        }
                });

                return users;
            },

            openPromoCode: function() {
                $('#input-promo-container').show();
            },

            assignPromoCode: function() {
                var users = this.getSelectedUsers();
                users.forEach(function(user){
                    user.assign_promo_code($('#select-promo-code').val());
                });
                $('#input-promo-container').hide();
                window.history.go(-1);
            },

            init: function() {
                this._super();
                // cannot have template in home.pt as pt complains
                this.set('template', Ember.Handlebars.compile(user_change_status_dialog_html));
            },
        });
    }
);
