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

            detailsFirstName: FIRST_NAME,
            detailsLastName: LAST_NAME,
            detailsEmail: EMAIL,
            detailsBusinessLocation: COUNTRY,
            detailsNumOfPeople: NUMBER_OF_PEOPLE,
            detailsNumOfServers: NUMBER_OF_SERVERS,
            detailsCompanyName: COMPANY_NAME,
            detailsCreditCard: CARD,
            
            creditCardDummy: '****-****-****-' + CARD,
        });
    }
);
