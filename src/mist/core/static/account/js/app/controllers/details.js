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
                        'first_name'       : this.detailsFirstName,
                        'last_name'        : this.detailsLastName,
                        'company_name'     : this.detailsCompanyName,
                        'country'          : this.detailsBusinessLocation,
                        'number_of_servers': this.detailsNumOfServers,
                        'number_of_people' : this.detailsNumOfPeople
                    }).success(function() {
                        that.set('detailsSaved', true);
                        Mist.notificationController.notify('Account details saved!');
                    }).error(function(message) {
                        Mist.notificationController.notify('Failed to save details: ' + message);
                    }).complete(function() {
                        that.set('savingDetails', false);
                    });

                } else {
                    Mist.notificationController.notify('Please fill all availble areas');
                }
            },

            detailsReadyObserver: function() {
                var ready = false;
                if (this.detailsLastName && this.detailsFirstName && this.detailsCompanyName &&
                    this.detailsNumOfPeople && this.detailsNumOfServers && this.detailsBusinessLocation) {
                        ready = true;
                }
                this.set('detailsReady', ready);
            }.observes('detailsLastName',
                       'detailsFirstName',
                       'detailsCompanyName',
                       'detailsNumOfPeople',
                       'detailsNumOfServers',
                       'detailsBusinessLocation')
        });
    }
);
