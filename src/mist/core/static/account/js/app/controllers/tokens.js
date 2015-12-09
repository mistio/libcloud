define('app/controllers/tokens', ['ember'],
    /**
     *  Tokens Controller
     *
     *  @returns Class
     */
    function() {
        return Ember.Object.extend({

            model: [],
            newToken: Ember.Object.create({
                name: null,
                value: null,
                clear: function () {
                    this.setProperties({
                        name: null,
                        value: null
                    });
                }
            }),

            load: function() {

                var that = this;

                // Creating the plans into an ember.run.next loop
                // because the models' init function needs to access
                // the plansController
                Ember.run.next(function() {
                    Mist.tokens.forEach(function(token, index) {
                        token.weightIndex = index;

                        created_at = token.created_at.split(" ").join("T")+"Z"
                        last_accessed_at = token.last_accessed_at.split(" ").join("T")+"Z"
                        token.created_at = new Date(created_at).toString()
                        token.last_accessed_at = new Date(last_accessed_at).toString()
                        token.created_at = new Date(token.created_at).getTimeFromNow()
                        token.last_accessed_at = new Date(token.last_accessed_at).getTimeFromNow()

                        that.model.pushObject(token);
                    });
                });

            }.on('init'),

            clear: function() {
                this.newToken.clear();
            },

            reload: function() {
                this.set('model', []);
                this.load();
            },

            removeToken: function(id) {
                Mist.tokens = Mist.tokens.rejectBy("id", id)
                this.reload()
            },

            revokeToken: function(id) {
                Mist.ajax.DELETE('/tokens', {
                    'id': id
                 })
                .success(function() {
                    Mist.notificationController.notify('Api token revoked');
                    Mist.tokensController.removeToken(id)
                })
                .error(function(message) {
                    Mist.notificationController.notify('An error occured: ' + message);
                });

            },

            createToken: function() {
                name = Mist.tokensController.newToken.name

                Mist.ajax.POST('/tokens', {
                    'name': name
                 })
                .success(function(result) {
                    Mist.notificationController.notify('Api token created');
                    console.log(result)
                    Mist.tokensController.newToken.set("value" , result.token);
                })
                .error(function(message) {
                    Mist.notificationController.notify('An error occured: ' + message);
                });

            },

            close: function() {
                this.clear();
            }
        });
    }
);
