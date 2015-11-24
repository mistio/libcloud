define('app/views/feedback', ['app/views/templated'],
    /**
     *
     * Feedback page
     *
     * @returns Class
     */
    function(TemplatedView) {
        return App.FeedbackView = TemplatedView.extend({
            templateName: 'feedback',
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
            canChangePage: Ember.computed('Mist.detailsController.detailsLastName', 'Mist.detailsController.detailsFirstName', 'Mist.detailsController.detailsCompanyName', 'Mist.detailsController.detailsNumOfPeople', 'Mist.detailsController.detailsNumOfServers', 'Mist.detailsController.detailsBusinessLocation', 'Mist.feedbackController.detailsHosted.[]', function() {
                return Mist.detailsController.detailsLastName && Mist.detailsController.detailsFirstName && Mist.detailsController.detailsCompanyName && Mist.detailsController.detailsNumOfPeople && Mist.detailsController.detailsNumOfServers && Mist.detailsController.detailsBusinessLocation && Mist.feedbackController.detailsHosted.length;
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

            didInsertElement: function() {
                setTimeout(function() {
                    $('#feedback-dialog').popup();
                    $('#feedback-dialog').popup('open');
                }, '1000');
            },

            hostedOther: function() {
                if ($('#hosted-other').prop('disabled')) {
                    $('#hosted-other').textinput('enable');
                } else {
                    $('#hosted-other').textinput('disable');
                }
            },

            discoverOther: function() {
                $('#discover-other').textinput('enable');
            },

            discoverDisableOther: function() {
                $('#discover-other').textinput('disable');
            },

            alternativeNone: function() {
                $('#alternatives-other').textinput('disable');
            },

            alternativeOther: function() {
                $('#alternatives-other').textinput('enable');
            },

            sendFeedback: function() {
                $('#details-first-name-required').hide();
                $('#details-last-name-required').hide();
                $('#details-company-required').hide();
                $('#details-country-required').hide();
                $('#details-number_of_people-required').hide();
                $('#details-number_of_servers-required').hide();

                if ($('#details-user-first-name').val() && $('#details-user-last-name').val() && $('#details-company-name').val() && $('#details-country').val() && $('#details-number_of_people').val() && $('#details-number_of_servers').val()) {
                    $('#feedback-dialog .ajax-loader').show();
                    $('#send-feedback').addClass('ui-disabled');

                    var hosted = []
                    for (var i = 0; i < $('#details-hosted input:checked').length; i++) {
                        if ($($('#details-hosted input:checked')[i]).val() != 'other') {
                            hosted.push($($('#details-hosted input:checked')[i]).val());
                        } else {
                            hosted.push($('#details-hosted #hosted-other').val());
                        }
                    }

                    if ($('#details-discover input:checked').val() == 'other') {
                        var discover = $('#discover-other').val();
                    } else {
                        var discover = $('#details-discover input:checked').val();
                    }

                    if ($('#details-alternatives input:checked').val() == 'other') {
                        var alternatives = $('#alternatives-other').val();
                    } else {
                        var alternatives = $('#details-alternatives input:checked').val();
                    }

                    Mist.ajax.POST('/account', {
                        "action": 'update_details',
                        "first_name": $('#details-user-first-name').val(),
                        "last_name": $('#details-user-last-name').val(),
                        "company_name": $('#details-company-name').val(),
                        "country": $('#details-country').val(),
                        "number_of_servers": $('#details-number_of_servers').val(),
                        "number_of_people": $('#details-number_of_people').val(),
                        "hosted": hosted,
                        "discover": discover,
                        "satisfied": $('#details-satisfied').val(),
                        "alternatives": alternatives,
                        "improve": $('#details-improve').val(),
                        "feedback": true,
                    }).success(function() {
                        $('#feedback-dialog').popup('close');
                        window.location.replace("/");
                    }).error(function(message) {
                        Mist.notificationController.notify('Error: ' + message);
                    }).complete(function() {
                        $('#feedback-dialog .ajax-loader').hide();
                        $('#send-feedback').removeClass('ui-disabled');
                    })
                } else {
                    if (!($('#details-user-first-name').val())) {
                        $('#page-one').show();
                        $('#page-two').hide();
                        $('#details-user-first-name').focus();
                        $('#details-first-name-required').show();
                    } else if (!($('#details-user-last-name').val())) {
                        $('#page-one').show();
                        $('#page-two').hide();
                        $('#details-user-last-name').focus();
                        $('#details-last-name-required').show();
                    } else if (!($('#details-company-name').val())) {
                        $('#page-one').show();
                        $('#page-two').hide();
                        $('#details-company-name').focus();
                        $('#details-company-required').show();
                    } else if (!($('#details-country').val())) {
                        $('#page-one').show();
                        $('#page-two').hide();
                        $('#details-country').focus();
                        $('#details-country-required').show();
                    } else if (!($('#details-number_of_servers').val())) {
                        $('#page-one').show();
                        $('#page-two').hide();
                        $('#details-number_of_servers').focus();
                        $('#details-number_of_servers-required').show();
                    } else if (!($('#details-number_of_people').val())) {
                        $('#page-one').show();
                        $('#page-two').hide();
                        $('#details-number_of_people').focus();
                        $('#details-number_of_people-required').show();
                    }
                }
            },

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
                    var satisfaction = this._selectedValue(this.$('select#details-satisfied')[0], this.get('options_satisfaction'));
                    Mist.feedbackController.changeSatisfaction(satisfaction.val);
                },

                changeDiscover: function() {
                    var discover = this._selectedValue(this.$('select#details-discover')[0], this.get('options_discover'));
                    Mist.feedbackController.changeDiscover(discover.val);
                },

                changeAlternative: function() {
                    var alternative = this._selectedValue(this.$('select#details-alternative')[0], this.get('options_alternative'));
                    Mist.feedbackController.changeAlternative(alternative.val);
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
