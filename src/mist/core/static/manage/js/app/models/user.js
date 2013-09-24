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
                if (this.last_login) {
                	var date = new Date();
                	a = date.getFullYear(this.last_login)+'-'+ (date.getMonth(this.last_login) + 1) + '-' + date.getDate(this.last_login);
					return a;
                } else {
                    return "never";
                }
            }.property('activation_date'),
            
            activationDate: function() {
                if (this.activation_date) {
                	var date = new Date();
                	a = date.getFullYear(this.activation_date)+'-'+ (date.getMonth(this.activation_date) + 1) + '-' + date.getDate(this.activation_date);                	
                    return a;
                } else {
                    return "not activated";
                }
            }.property('activation_date'),

            invitationDate: function() {
                if (this.invitation_date) {
                	var date = new Date();
                	a = date.getFullYear(this.invitation_date)+'-'+ (date.getMonth(this.invitation_date) + 1) + '-' + date.getDate(this.invitation_date);                	
                    return a;
                } else {
                    return false;
                }
            }.property('invitation_date'),
            
            invitationAcceptedDate: function() {
                if (this.invitation_accepted) {
                	var date = new Date();
                	a = date.getFullYear(this.invitation_accepted)+'-'+ (date.getMonth(this.invitation_accepted) + 1) + '-' + date.getDate(this.invitation_accepted);                	
                    return a;                	
                } else {
                    return false;
                }
            }.property('invitation_accepted'),            
            
            registrationDate: function() {
                if (this.registration_date) {
                	var date = new Date();
                	a = date.getFullYear(this.registration_date)+'-'+ (date.getMonth(this.registration_date) + 1) + '-' + date.getDate(this.registration_date);                	
                    return a;                	
                } else {
                    return "not activated";
                }
            }.property('activation_date'),

            isAdmin: function(){
                if(this.role == "Admin"){
                    return true;
                } else {
                    return false;
                }
            },

            isConfirmed: function(){
                if(this.status == "confirmed"){
                    return true;
                } else {
                    return false;
                }
            },

            delete_user: function() {
                console.log('Deleting user', this.email);

                var that = this;
                $.ajax({
                    url: 'users/' + that.email,
                    type: 'DELETE',
                    headers: { "cache-control": "no-cache" },
                    data: 'action=delete',
                    success: function(data) {
                        info('Successfully deleted user', that.email);
                        Mist.usersController.removeObject(that);
                    },
                    error: function(jqXHR, textstate, errorThrown) {
                        error(textstate, errorThrown, 'when sending deleting user',
                                that.email);
                    }
                });
            },

            assign_promo_code: function(promo_code) {
                var that = this;
                var payload = {};                

                payload = {'action': 'assign_promo_code', 'promo_code' : promo_code};

                $('#dialog-change-status .ajax-loader').show();                
                $.ajax({
                    url: 'users/' + that.email,
                    type: 'POST',
                    headers: { "cache-control": "no-cache" },
                    data: payload,
                    success: function(data) {
                        $('#dialog-change-status .ajax-loader').hide();                                        
                        $('#input-promo-container').hide();
                        window.history.go(-1);                                                
                    },
                    error: function(jqXHR, textstate, errorThrown) {
                        $('#dialog-change-status .ajax-loader').hide();
                        alert(jqXHR.responseText);
                        $('#input-promo-container').hide();
                    }
                });
            },
            
            update_user: function(new_status, grant_admin) {
                console.log('Updating user ', this.email);

                var that = this;
                var payload = {};

                if (new_status == ''){
                    payload = {'grant_admin' : grant_admin}
                } else {
                    payload = {'change_status' : new_status}
                }

                $.ajax({
                    url: 'users/' + that.email,
                    type: 'POST',
                    headers: { "cache-control": "no-cache" },
                    data: payload,
                    success: function(data) {
                        if (new_status == '') {
                            if (grant_admin == 1) {
                                that.set('role', 'Admin');
                            } else {
                                that.set('role', '');
                            }
                        } else {
                            that.set('status', new_status);
                        }
                        info('Succesfully updated user', that.email);
                    },
                    error: function(jqXHR, textstate, errorThrown) {
                        error(textstate, errorThrown, 'when updating user',
                                that.email);
                    }
                });
            },

            prettyDate: function(date){
                var prt_date = new Date(date*1000);
                var formatted_date = prt_date.getDate() + '/' + prt_date.getMonth() + '/' + prt_date.getFullYear() + ' ' + prt_date.getHours() + ':' +  prt_date.getMinutes();
                return formatted_date;
            }
        });
    }
);
