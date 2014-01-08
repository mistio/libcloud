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

            extendCurrentPlan: function() {
                $('#extend-plan-bundle').slideDown();
            },
            
            extendCurrentPlanOk: function() {
                var days = $('#extend-plan-bundle input').val();
                var users = this.getSelectedUsers();
                users.forEach(function(user) {
                    $.ajax({
                        url: '/users/' + user.email,
                        type: 'POST',
                        data: JSON.stringify({
                            'action': 'extend_plan',
                            'days': days,
                        }),
                        success: function(data) {
                            $('#extend-plan-bundle').slideUp();
                        },
                        error: function(jqXHR) {
                            alert(jqXHR.responseText);
                        }
                    });
                });
            },            

            grant_admin: function() {
                var users = this.getSelectedUsers();
                users.forEach(function(user){
                    user.update_user('',1);
                });
                window.history.go(-1);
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
                users.forEach(function(user) {
                    user.assign_promo_code($('.promo-collapsible h2 .ui-btn-text').text());
                });
            },

            selectPromo: function(promo) {
                info(promo);
                $('.promo-collapsible span.ui-btn-text').text(promo.context);
                $('.promo-collapsible').trigger('collapse');                
                return false;               
            },

            init: function() {
                this._super();
                // cannot have template in home.pt as pt complains
                this.set('template', Ember.Handlebars.compile(user_change_status_dialog_html));
            },
        });
    }
);
