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

            grant_admin: function() {
                console.log('Grantin admin rights to ', this.email);

                var that = this;
                $.ajax({
                    url: 'users/' + that.email,
                    type: 'POST',
                    headers: { "cache-control": "no-cache" },
                    data: {'grant_admin': 1},
                    success: function(data) {
                        that.set('role', 'Admin');
                        info('Succesfully granted admin rights to', that.email);
                    },
                    error: function(jqXHR, textstate, errorThrown) {
                        error(textstate, errorThrown, 'when granting admin rights to user',
                                that.email);
                    }
                });
            },

            remove_admin: function() {
                console.log('Removing admin rights from ', this.email);

                var that = this;
                $.ajax({
                    url: 'users/' + that.email,
                    type: 'POST',
                    headers: { "cache-control": "no-cache" },
                    data: {'grant_admin': 0},
                    success: function(data) {
                        that.set('role', '');
                        info('Succesfully temoved admin rights from', that.email);
                    },
                    error: function(jqXHR, textstate, errorThrown) {
                        error(textstate, errorThrown, 'when removing admin rights from user',
                                that.email);
                    }
                });
            },

            make_pending: function() {
                console.log('Change user to pending ', this.email);

                var that = this;
                $.ajax({
                    url: 'users/' + that.email,
                    type: 'POST',
                    headers: { "cache-control": "no-cache" },
                    data: {'change_status': 'pending'},
                    success: function(data) {
                        that.set('status', 'pending');
                        info('Succesfully change status to pending for ', that.email);
                    },
                    error: function(jqXHR, textstate, errorThrown) {
                        error(textstate, errorThrown, 'when changing status to pending for user',
                                that.email);
                    }
                });
            },

            make_confirmed: function() {
                console.log('Change user to confirmed ', this.email);

                var that = this;
                $.ajax({
                    url: 'users/' + that.email,
                    type: 'POST',
                    headers: { "cache-control": "no-cache" },
                    data: {'change_status': 'confirmed'},
                    success: function(data) {
                        that.set('status', 'confirmed');
                        info('Succesfully change status to confirmed for ', that.email);
                    },
                    error: function(jqXHR, textstate, errorThrown) {
                        error(textstate, errorThrown, 'when changing status to confirmed for user',
                                that.email);
                    }
                });
            },
        });
    }
);
