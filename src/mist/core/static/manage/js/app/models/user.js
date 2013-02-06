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

            delete: function() {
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
        });
    }
);
