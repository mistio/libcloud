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
                id: null,
                name: null,
                value: null,
                clear: function() {
                    this.setProperties({
                        id: null,
                        name: null,
                        value: null
                    });
                }
            }),
            passwordCurrent: null,
            formReady: null,
            savingToken: null,

            load: function() {
                var that = this;
                that.tokensReadyObserver();

                // Creating the plans into an ember.run.next loop
                // because the models' init function needs to access
                // the plansController
                Ember.run.next(this, function() {
                    Mist.tokens.forEach(function(token) {
                        this.model.pushObject(this._processToken(token));
                    }, this);
                });

            }.on('init'),

            clear: function() {
                this.newToken.clear();
                this.setProperties({
                    'passwordCurrent': null,
                    'formReady': false
                });
            },

            close: function() {
                this.clear();
            },

            removeToken: function(id) {
                this.set('model', this.model.rejectBy("id", id))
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
                var that = this;
                this.set('savingToken', true);
                Mist.ajax.POST('/tokens', {
                        'name': this.newToken.name,
                        'password': this.get('passwordCurrent'),
                        'email': EMAIL,
                        'session.id': this._getCookie('session.id')
                    })
                    .success(function(result) {
                        that.set('savingToken', true);
                        Mist.notificationController.notify('Api token created');
                        that._updateToken(result);
                    })
                    .error(function(message) {
                        that.set('savingToken', true);
                        Mist.notificationController.notify('An error occured: ' + message);
                    });

            },

            _updateToken: function(data) {
                Ember.run.scheduleOnce('afterRender', this, function() {
                    this.newToken.setProperties({
                        'id': data.id,
                        'value': data.token,
                        'created_at': data.created_at,
                        'last_accessed_at': data.last_accessed_at
                    });
                    this.model.pushObject(this.newToken);
                });
            },

            _getCookie: function(cname) {
                var name = cname + "=";
                var ca = document.cookie.split(';');
                for (var i = 0; i < ca.length; i++) {
                    var c = ca[i];
                    while (c.charAt(0) == ' ') c = c.substring(1);
                    if (c.indexOf(name) == 0) return c.substring(name.length, c.length);
                }
                return "";
            },

            _processToken: function(token) {
                created_at = token.created_at.split(" ").join("T") + "Z";
                last_accessed_at = token.last_accessed_at.split(" ").join("T") + "Z";
                token.created_at = new Date(created_at).toString();
                token.last_accessed_at = new Date(last_accessed_at).toString();
                token.created_at = new Date(token.created_at).getTimeFromNow();
                token.last_accessed_at = new Date(token.last_accessed_at).getTimeFromNow();

                return token;
            },

            //
            // Observers
            //

            tokensReadyObserver: function() {
                var formReady = false;
                if (this.newToken.name && this.passwordCurrent && this._getCookie('session.id')) {
                    formReady = true;

                    if (formReady && this.savingToken) {
                        formReady = false;
                    }
                }
                this.set('formReady', formReady);
            }.observes('passwordCurrent', 'newToken.name'),
        });
    }
);
