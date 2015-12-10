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
                this.tokensReadyObserver();

                Ember.run.next(this, function() {
                    Mist.tokens.forEach(function(token) {
                        this.model.pushObject(token);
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
