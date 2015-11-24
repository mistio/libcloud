define('app/controllers/feedback', [
    'ember',
    ],
    /**
     * Feedback Controller
     *
     * @returns Class
     */
    function() {
        return Ember.Object.extend({

            detailsHosted: [],
            extraHosted: null,
            detailsSatisfaction: null,
            detailsDiscover: null,
            extraDiscover: null,
            detailsAlternative: null,
            extraAlternative: null,
            detailsImprove: null,
            formReady: null,
            savingDetails: false,

            changeHosted: function(checked, val) {
                if (checked) {
                    this.get('detailsHosted').pushObject(val);
                } else {
                    this.get('detailsHosted').removeObject(val);
                }

                if (val == 'other') {
                    this.set('extraHosted', null);
                }
            },

            changeSatisfaction: function(detailsSatisfaction) {
                this.set('detailsSatisfaction', detailsSatisfaction);
            },

            changeDiscover: function(detailsDiscover) {
                this.set('detailsDiscover', detailsDiscover);
            },

            changeAlternative: function(detailsAlternative) {
                this.set('detailsAlternative', detailsAlternative);
            },

            updateFormReady: function() {
                var formReady = false;

                if (this.get('detailsSatisfaction') &&
                this.get('detailsDiscover') &&
                this.get('detailsAlternative') &&
                this.get('detailsImprove')) {
                    formReady = true;
                }

                if (this.get('detailsDiscover') == 'other' && !this.get('extraDiscover')) {
                    formReady = false;
                }

                if (this.get('detailsAlternative') == 'other' && !this.get('extraAlternative')) {
                    formReady = false;
                }

                if (this.get('savingDetails')) {
                    formReady = false;
                }

                this.set('formReady', formReady);
            },

            discoverObserver: function() {
                this.set('extraDiscover', null);
            }.observes('detailsDiscover'),

            alternativeObserver: function() {
                this.set('extraAlternative', null);
            }.observes('detailsAlternative'),

            formObserver: function () {
                Ember.run.once(this, 'updateFormReady');
            }.observes('detailsSatisfaction', 'detailsDiscover', 'extraDiscover', 'detailsAlternative', 'extraAlternative', 'detailsImprove')
        });
    }
);
