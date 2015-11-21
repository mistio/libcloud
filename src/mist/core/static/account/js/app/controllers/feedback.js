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
            extraDiscover: null,
            detailsAlternative: null,
            extraAlternative: null,

            changeSatisfaction: function(detailsSatisfaction) {
                this.set('detailsSatisfaction', detailsSatisfaction);
            },

            changeDiscover: function(detailsDiscover) {
                this.set('detailsDiscover', detailsDiscover);
            },

            changeAlternative: function(detailsAlternative) {
                this.set('detailsAlternative', detailsAlternative);
            },

            discoverObserver: function() {
                this.set('extraDiscover', null);
            }.observes('detailsDiscover'),

            alternativeObserver: function() {
                this.set('extraAlternative', null);
            }.observes('detailsAlternative')
        });
    }
);
