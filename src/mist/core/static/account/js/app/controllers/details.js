define('app/controllers/details', [
    'ember',
    ],
    /**
     * Details Controller
     *
     * @returns Class
     */
    function() {
        return Ember.Object.extend({


            savingDetails: null,
            savingPassword: null,

            detailsSaved: null,
            detailsReady: null,
            detailsEmail: EMAIL,
            detailsPromos: PROMO_CODES,
            detailsCreditCard: CARD,
            detailsLastName: LAST_NAME,
            detailsFirstName: FIRST_NAME,
            detailsCompanyName: COMPANY_NAME,
            detailsBusinessLocation: COUNTRY,
            detailsNumOfPeople: NUMBER_OF_PEOPLE,
            detailsNumOfServers: NUMBER_OF_SERVERS,

            passwordReady: null,
            passwordCurrent: null,
            passwordNew: null,
            passwordRepeat: null,

            creditCardDummy: '****-****-****-' + CARD,

            init: function() {
                this._super();
                this.detailsReadyObserver();
            },

            allDetailsSubmited: function() {
                if ( this.detailsSaved || (LAST_NAME && FIRST_NAME && COMPANY_NAME &&
                                           COUNTRY && NUMBER_OF_PEOPLE && NUMBER_OF_SERVERS)) {
                    return true;
                }
                return false;
            },

            saveDetails: function() {

                if (this.detailsReady) {

                    var that = this;
                    this.set('savingDetails', true);
                    Mist.ajax.POST('/account', {
                        'action'           : 'update_details',
                        'first_name'       : that.detailsFirstName,
                        'last_name'        : that.detailsLastName,
                        'company_name'     : that.detailsCompanyName,
                        'country'          : that.detailsBusinessLocation,
                        'number_of_servers': that.detailsNumOfServers,
                        'number_of_people' : that.detailsNumOfPeople
                    }).success(function() {
                        that.set('detailsSaved', true);
                        Mist.notificationController.notify('Account details saved!');
                    }).error(function(message) {
                        Mist.notificationController.notify('Failed to save details: ' + message);
                    }).complete(function() {
                        that.set('savingDetails', false);
                    });

                } else {
                    Mist.notificationController.notify('Please fill all available areas');
                }
            },

            savePassword: function() {
                if (!this.passwordReady) {
                    Mist.notificationController.notify('Error: Please fill all available areas');
                    $('#current-password').focus();
                } else {
                    if (this.passwordNew !== this.passwordRepeat) {
                        Mist.notificationController.notify('Error: Passwords do not mach');
                        $('#new-password').focus();
                    } else if (this.passwordNew.length < 6) {
                        Mist.notificationController.notify('Error: Password should be at least 6 characters long');
                        $('#new-password').focus();
                    } else if ((!this.passwordNew.match(/([0-9])/) && !this.passwordNew.match(/([!,%,&,@,#,$,^,*,?,_,~])/)) || !this.passwordNew.match(/([a-zA-Z])/)) {
                        Mist.notificationController.notify('Error: Password should have at least one special character or number and a letter');
                        $('#new-password').focus();
                    } else {
                        var that = this;
                        this.set('savingPassword', true);
                        Mist.ajax.POST('/account', {
                            "action": 'update_password',
                            "current_password": that.passwordCurrent,
                            "password": that.passwordNew
                        }).success(function() {
                            that.setProperties({
                                passwordCurrent: null,
                                passwordNew: null,
                                passwordRepeat: null
                            });
                            $('#security :input').blur();
                            Mist.notificationController.notify('Your password was successfully updated');
                        }).error(function(message) {
                            Mist.notificationController.notify(message);
                        }).complete(function() {
                            that.set('savingPassword', false);
                        });
                    }
                }
            },

            changeCountry: function(detailsBusinessLocation) {
                this.set('detailsBusinessLocation', detailsBusinessLocation);
            },

            changeNumOfPeople: function(detailsNumOfPeople) {
                this.set('detailsNumOfPeople', detailsNumOfPeople);
            },

            changeNumOfServers: function(detailsNumOfServers) {
                this.set('detailsNumOfServers', detailsNumOfServers);
            },

            // 
            // Observers
            // 

            detailsReadyObserver: function() {
                var ready = false;
                if (this.detailsLastName && this.detailsFirstName && this.detailsCompanyName &&
                    this.detailsNumOfPeople && this.detailsNumOfServers && this.detailsBusinessLocation) {
                        ready = true;

                    if (ready && this.savingDetails) {
                        ready = false;
                    }
                }
                this.set('detailsReady', ready);
            }.observes('detailsLastName',
                       'detailsFirstName',
                       'detailsCompanyName',
                       'detailsNumOfPeople',
                       'detailsNumOfServers',
                       'detailsBusinessLocation',
                       'savingDetails'),

            passwordReadyObserver: function() {
                var ready = false;
                if (this.passwordCurrent && this.passwordNew && this.passwordRepeat) {
                    ready = true;

                    if (ready && this.savingPassword) {
                        ready = false;
                    }
                }
                this.set('passwordReady', ready);
            }.observes('passwordCurrent',
                       'passwordNew',
                       'passwordRepeat',
                       'savingPassword')
        });
    }
);
