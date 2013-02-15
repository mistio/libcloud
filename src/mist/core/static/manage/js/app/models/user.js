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
            activation_date: null,
            activation_key: null,
            status: null,
            backends: null,
            keypairs: null,
            role: null,

            prettyDate: function() {
                if (this.activation_date) {
                    var act_date = new Date(this.activation_date*1000);
                    var formatted_date = act_date.getDate() + '/' + act_date.getMonth() + '/' + act_date.getFullYear() + ' ' + act_date.getHours() + ':' +  act_date.getMinutes();
                    return formatted_date;
                } else {
                    return "not activated";
                }
            }.property('formatted_date'),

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
        });
    }
);
