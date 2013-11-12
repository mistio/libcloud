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

            detailsReady: null,
            detailsEmail: EMAIL,
            detailsCreditCard: CARD,
            detailsLastName: LAST_NAME,
            detailsFirstName: FIRST_NAME,
            detailsCompanyName: COMPANY_NAME,
            detailsBusinessLocation: COUNTRY,
            detailsNumOfPeople: NUMBER_OF_PEOPLE,
            detailsNumOfServers: NUMBER_OF_SERVERS,
            
            creditCardDummy: '****-****-****-' + CARD,

            saveDetails: function() {
                if (this.detailsReady) {
                    
                    $('#account-details .ajax-loader').show();
                    $('#save-details').addClass('ui-disabled');
                    
                    var payload = {
                        'action'           : 'update_details',
                        'first_name'       : this.detailsFirstName,
                        'last_name'        : this.detailsLastName,
                        'company_name'     : this.detailsCompanyName,
                        'country'          : this.detailsBusinessLocation,
                        'number_of_servers': this.detailsNumOfServers,
                        'number_of_people' : this.detailsNumOfPeople
                    };
                    $.ajax({
                        url: '/account',
                        type: 'POST',
                        dataType: 'json',
                        headers: { 'cache-control': 'no-cache' },
                        data: JSON.stringify(payload),
                        success: function(result) {
                            $('#account-details .ajax-loader').hide();
                            $('#save-details').removeClass('ui-disabled');
                        },
                        error: function(jqXHR, textstate, errorThrown){
                            Mist.notificationController.notify('Error saving details: ' + jqXHR.responseText);
                            $('#account-details .ajax-loader').hide();
                            $('#save-details').removeClass('ui-disabled');
                        }
                    });
                } else {
                    Mist.notificationController.notify('Please fill all availble fields');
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
