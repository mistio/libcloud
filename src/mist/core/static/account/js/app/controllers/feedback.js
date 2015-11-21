define('app/controllers/feedback', [
    'ember',
    ],
    /**
     * Details Controller
     *
     * @returns Class
     */
    function() {
        return Ember.Object.extend({

            detailsSatisfaction: null,
            detailsDiscover: null,
            alternativeDiscover: null,

            changeSatisfaction: function(detailsSatisfaction) {
                this.set('detailsSatisfaction', detailsSatisfaction);
            },

            changeDiscover: function(detailsDiscover) {
                this.set('detailsDiscover', detailsDiscover);
            },

            discoverObserver: function() {
                this.set('alternativeDiscover', null);
            }.observes('detailsDiscover')
        });
    }
);
