define('app/views/feedback', ['app/views/templated'],
    /**
     *
     * Feedback page
     *
     * @returns Class
     */
    function(TemplatedView) {
        return App.FeedbackView = TemplatedView.extend({
            layoutName: 'feedback',
            countries: Ember.computed(function() {
                return Mist.countries;
            }),
            number_of_people: ["1-5", "6-20", "21-100", "100+"],
            number_of_servers: ["1-5", "6-20", "21-100", "100+"],
            hasExtraHosted: null,
            options_satisfaction: [{
                title: "Excited!",
                val: "excited"
            }, {
                title: "It works",
                val: "itworks"
            }, {
                title: "Not sure yet",
                val: "notsureyet"
            }, {
                title: "Disappointed",
                val: "disappointed"
            }, {
                title: "Very disappointed - I no longer use mist.io",
                val: "verydissapointed"
            }],
            options_discover: [{
                title: "Blog",
                val: "blog"
            }, {
                title: "Friend or colleague",
                val: "friend"
            }, {
                title: "Search engine (e.g. Google, Yahoo!)",
                val: "search"
            }, {
                title: "Facebook",
                val: "facebook"
            }, {
                title: "Twitter",
                val: "twitter"
            }, {
                title: "Other",
                val: "other"
            }],
            hasExtraDiscover: false,
            options_alternative: [{
                title: "No",
                val: "none"
            }, {
                title: "Yes",
                val: "other"
            }],
            hasExtraAlternative: false,
            firstPage: true,
            canChangePage: Ember.computed('Mist.detailsController.detailsLastName', 'Mist.detailsController.detailsFirstName', 'Mist.detailsController.detailsCompanyName', 'Mist.detailsController.detailsNumOfPeople', 'Mist.detailsController.detailsNumOfServers', 'Mist.detailsController.detailsBusinessLocation', 'Mist.feedbackController.detailsHosted.[]', 'Mist.feedbackController.extraHosted', function() {
                var valid = false;

                if (Mist.detailsController.detailsLastName && Mist.detailsController.detailsFirstName && Mist.detailsController.detailsCompanyName && Mist.detailsController.detailsNumOfPeople && Mist.detailsController.detailsNumOfServers && Mist.detailsController.detailsBusinessLocation && Mist.feedbackController.detailsHosted.length) {
                    valid = true;
                }

                if (Mist.feedbackController.detailsHosted.indexOf('other') > -1 && !Mist.feedbackController.extraHosted) {
                    valid = false;
                }

                return valid;
            }),
            pageTitle: Ember.computed('firstPage', function() {
                return this.get('firstPage') ? 'Feedback (Page 1 of 2)' : 'Feedback (Page 2 of 2)';
            }),
            logout: true,

            load: function () {
                if ($('.ember-checkbox').checkboxradio) {
                    $('.ember-checkbox').checkboxradio().checkboxradio('refresh');
                }
            }.on('didInsertElement'),

            _selectedValue: function(el, values) {
                var selectedIndex = el.selectedIndex - 1;
                return selectedIndex > -1 ? values[selectedIndex] : null;
            },

            _renderFields: function() {
                Ember.run.schedule('afterRender', this, function() {
                    $('body').enhanceWithin();
                });
            },

            actions: {
                changePage: function() {
                    this.toggleProperty('firstPage');
                    this._renderFields();
                },

                sendFeedback: function() {
                    Mist.feedbackController.sendFeedback();
                },

                toggleHostedSelection: function(hosted) {
                    var checked = $('#' + hosted).prop('checked'), val = $('#' + hosted).val();

                    if (val == 'other') {
                        this.set('hasExtraHosted', checked);
                        this._renderFields();
                    }

                    Mist.feedbackController.changeHosted(checked, val);
                },

                changeCountry: function() {
                    var country = this._selectedValue(this.$('select#details-country')[0], this.get('countries'));
                    Mist.detailsController.changeCountry(country);
                },

                changeNumOfPeople: function() {
                    var numOfPeople = this._selectedValue(this.$('select#details-num-of-people')[0], this.get('number_of_people'));
                    Mist.detailsController.changeNumOfPeople(numOfPeople);
                },

                changeNumOfServers: function() {
                    var numOfServers = this._selectedValue(this.$('select#details-num-of-servers')[0], this.get('number_of_servers'));
                    Mist.detailsController.changeNumOfServers(numOfServers);
                },

                changeSatisfaction: function() {
                    var satisfaction = this._selectedValue(this.$('select#details-satisfied')[0], this.get('options_satisfaction')), val = satisfaction ? satisfaction.val : satisfaction;
                    Mist.feedbackController.changeSatisfaction(val);
                },

                changeDiscover: function() {
                    var discover = this._selectedValue(this.$('select#details-discover')[0], this.get('options_discover')), val = discover ? discover.val : discover;
                    Mist.feedbackController.changeDiscover(val);
                },

                changeAlternative: function() {
                    var alternative = this._selectedValue(this.$('select#details-alternative')[0], this.get('options_alternative')), val = alternative ? alternative.val : alternative;
                    Mist.feedbackController.changeAlternative(val);
                },
            },

            extraDiscoverObserver: function() {
                this.set('hasExtraDiscover', Mist.feedbackController.detailsDiscover == 'other');
                this._renderFields();
            }.observes('Mist.feedbackController.detailsDiscover'),

            extraAlternativeObserver: function() {
                this.set('hasExtraAlternative', Mist.feedbackController.detailsAlternative == 'other');
                this._renderFields();
            }.observes('Mist.feedbackController.detailsAlternative')
        });
    }
);
