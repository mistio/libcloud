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

            delete: function() {
                console.log('Deleting user', this.email);

                var that = this;
                /* $.ajax({
                    url: 'backends/' + this.backend.id + '/machines/' + this.id,
                    type: 'POST',
                    headers: { "cache-control": "no-cache" },
                    data: 'action=stop',
                    success: function(data) {
                        that.set('state', 'stopped');
                        info('Successfully sent stop to machine', that.name);
                    },
                    error: function(jqXHR, textstate, errorThrown) {
                        Mist.notificationController.notify('Error when sending stop to machine ' +
                                that.name);
                        error(textstate, errorThrown, 'when sending stop to machine',
                                that.name);
                    }
                });
                */
            },
        });
    }
);
