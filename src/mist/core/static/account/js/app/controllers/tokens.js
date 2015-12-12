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
                ttl: '0',
                clear: function() {
                    this.setProperties({
                        id: null,
                        name: null,
                        value: null,
                        ttl: '0'
                    });
                }
            }),
            tokenReady: null,
            passwordCurrent: null,
            formReady: null,
            formDataReady: null,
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
                    'tokenReady': false,
                    'formReady': false,
                    'formDataReady': false
                });
                this._renderFields();
            },

            close: function() {
                this.clear();
            },

            getToken: function(id) {
                var token = this.get('model').findBy('id', id);

                return token;
            },

            removeToken: function(id) {
                this.set('model', this.model.rejectBy("id", id))
            },

            revokeToken: function(id) {
                var token = this.getToken(id);

                Mist.ajax.DELETE('/tokens', {
                        'id': id
                    })
                    .success(function() {
                        Mist.notificationController.notify('Api token "' + token.name + '" revoked');
                        Mist.tokensController.removeToken(id)
                    })
                    .error(function(message) {
                        Mist.notificationController.notify('An error occured: ' + message);
                    });

            },

            createToken: function() {
                if (this.formReady) {
                    var that = this;
                    this.set('savingToken', true);
                    Mist.ajax.POST('/tokens', {
                            'name': this.newToken.name,
                            'ttl': this.newToken.ttl,
                            'password': this.get('passwordCurrent'),
                            'email': EMAIL,
                            'session.id': this._getCookie('session.id')
                        })
                        .success(function(result) {
                            that.set('savingToken', false);
                            Mist.notificationController.notify('Api token "' + that.newToken.name + '" created');
                            that._updateToken(result);
                        })
                        .error(function(message) {
                            that.set('savingToken', false);
                            Mist.notificationController.notify('An error occured: ' + message);
                        });
                }
            },

            createTokenData: function() {
                if (this.get('formDataReady')) {
                    this.set('tokenReady', true);
                    this._renderFields();
                }
            },

            _renderFields: function() {
                Ember.run.schedule('afterRender', this, function() {
                    $('body').enhanceWithin();
                });
            },

            _updateToken: function(data) {
                this.newToken.setProperties({
                    'id': data.id,
                    'value': data.token
                });
                var token = Ember.Object.create({
                    'id': data.id,
                    'name': data.name,
                    'token': this._formatValue(data.token),
                    'ttl': data.ttl,
                    'ip_address': data.ip_address,
                    'user_agent': data.user_agent,
                    'created_at': data.created_at,
                    'last_accessed_at': data.last_accessed_at
                });
                this.model.pushObject(token);
                this._renderFields();
            },

            _formatValue: function(val) {
                return val.substring(0, 4) + '...';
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

            tokenDataReadyObserver: function() {
                var formDataReady = false;

                var tokenName = this.get('newToken.name'),
                tokenTTL = this.get('newToken.ttl'),
                regex = /^\d+$/;

                if (tokenTTL && tokenName) {
                    formDataReady = true;
                }

                if (tokenTTL && !regex.test(tokenTTL)) {
                    formDataReady = false;
                    Mist.notificationController.notify('Please enter a valid number of secs');
                }

                if (tokenName) {
                    this.get('model').forEach(function(token) {
                        var name = token.name;
                        if (name == tokenName) {
                            formDataReady = false;
                            Mist.notificationController.notify('Please use a unique token name');
                        }
                    }, this);
                }

                this.set('formDataReady', formDataReady);
            }.observes('newToken.name', 'newToken.ttl'),

            tokensReadyObserver: function() {
                var formReady = false;

                if (this.formDataReady && this.passwordCurrent && this._getCookie('session.id')) {
                    formReady = true;

                    if (formReady && this.savingToken) {
                        formReady = false;
                    }
                }

                this.set('formReady', formReady);
            }.observes('formDataReady', 'passwordCurrent'),
        });
    }
);
