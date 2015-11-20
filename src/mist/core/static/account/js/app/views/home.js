define('app/views/home', ['app/views/templated'],
    /**
     *  Home View
     *
     *  @returns Class
     */
    function(TemplatedView) {
        return App.HomeView = TemplatedView.extend({

            //
            //  Properties
            //
            templateName: 'home',
            countries: ["Afghanistan", "Åland Islands", "Albania", "Algeria",
                        "American Samoa", "Andorra", "Angola", "Anguilla",
                        "Antarctica", "Antigua and Barbuda", "Argentina",
                        "Armenia", "Aruba", "Australia", "Austria",
                        "Azerbaijan", "Bahamas", "Bahrain", "Bangladesh",
                        "Barbados", "Belarus", "Belgium", "Belize", "Benin",
                        "Bermuda", "Bhutan", "Bolivia",
                        "Bosnia and Herzegovina", "Botswana", "Bouvet Island",
                        "Brazil", "British Indian Ocean Territory",
                        "Brunei Darussalam", "Bulgaria", "Burkina Faso",
                        "Burundi", "Cambodia", "Cameroon", "Canada",
                        "Cape Verde", "Cayman Islands",
                        "Central African Republic", "Chad", "Chile", "China",
                        "Christmas Island", "Cocos (Keeling) Islands",
                        "Colombia", "Comoros", "Congo",
                        "Congo, The Democratic Republic of the",
                        "Cook Islands", "Costa Rica", "Cote D'Ivoire",
                        "Croatia", "Cuba", "Cyprus", "Czech Republic",
                        "Denmark", "Djibouti", "Dominica",
                        "Dominican Republic", "Ecuador", "Egypt",
                        "El Salvador", "Equatorial Guinea", "Eritrea",
                        "Estonia", "Ethiopia", "Falkland Islands (Malvinas)",
                        "Faroe Islands", "Fiji", "Finland", "France",
                        "French Guiana", "French Polynesia",
                        "French Southern Territories", "Gabon", "Gambia",
                        "Georgia", "Germany", "Ghana", "Gibraltar", "Greece",
                        "Greenland", "Grenada", "Guadeloupe", "Guam",
                        "Guatemala", "Guernsey", "Guinea", "Guinea-Bissau",
                        "Guyana", "Haiti", "Heard Island and Mcdonald Islands",
                        "Holy See (Vatican City State)", "Honduras",
                        "Hong Kong", "Hungary", "Iceland", "India",
                        "Indonesia", "Iran, Islamic Republic Of", "Iraq",
                        "Ireland", "Isle of Man", "Israel", "Italy", "Jamaica",
                        "Japan", "Jersey", "Jordan", "Kazakhstan", "Kenya",
                        "Kiribati", "Korea, Democratic People'S Republic of",
                        "Korea, Republic of", "Kuwait", "Kyrgyzstan",
                        "Lao People'S Democratic Republic", "Latvia", "Lebanon",
                        "Lesotho", "Liberia", "Libyan Arab Jamahiriya",
                        "Liechtenstein", "Lithuania", "Luxembourg", "Macao",
                        "Macedonia, The Former Yugoslav Republic of",
                        "Madagascar", "Malawi", "Malaysia", "Maldives", "Mali",
                        "Malta", "Marshall Islands", "Martinique", "Mauritania",
                        "Mauritius", "Mayotte", "Mexico",
                        "Micronesia, Federated States of",
                        "Moldova, Republic of", "Monaco", "Mongolia",
                        "Montserrat", "Morocco", "Mozambique", "Myanmar",
                        "Namibia", "Nauru", "Nepal", "Netherlands",
                        "Netherlands Antilles", "New Caledonia", "New Zealand",
                        "Nicaragua", "Niger", "Nigeria", "Niue",
                        "Norfolk Island", "Northern Mariana Islands", "Norway",
                        "Oman", "Pakistan", "Palau",
                        "Palestinian Territory, Occupied", "Panama",
                        "Papua New Guinea", "Paraguay", "Peru", "Philippines",
                        "Pitcairn", "Poland", "Portugal", "Puerto Rico",
                        "Qatar", "Reunion", "Romania", "Russian Federation",
                        "RWANDA", "Saint Helena", "Saint Kitts and Nevis",
                        "Saint Lucia", "Saint Pierre and Miquelon",
                        "Saint Vincent and the Grenadines", "Samoa",
                        "San Marino", "Sao Tome and Principe", "Saudi Arabia",
                        "Senegal", "Serbia and Montenegro", "Seychelles",
                        "Sierra Leone", "Singapore", "Slovakia", "Slovenia",
                        "Solomon Islands", "Somalia", "South Africa",
                        "South Georgia and the South Sandwich Islands",
                        "Spain", "Sri Lanka", "Sudan", "Suriname",
                        "Svalbard and Jan Mayen", "Swaziland", "Sweden",
                        "Switzerland", "Syrian Arab Republic",
                        "Taiwan, Province of China", "Tajikistan",
                        "Tanzania, United Republic of", "Thailand",
                        "Timor-Leste", "Togo", "Tokelau", "Tonga",
                        "Trinidad and Tobago", "Tunisia", "Turkey",
                        "Turkmenistan", "Turks and Caicos Islands", "Tuvalu",
                        "Uganda", "Ukraine", "United Arab Emirates",
                        "United Kingdom", "United States",
                        "United States Minor Outlying Islands", "Uruguay",
                        "Uzbekistan", "Vanuatu", "Venezuela", "Viet Nam",
                        "Virgin Islands, British", "Virgin Islands, U.S.",
                        "Wallis and Futuna", "Western Sahara", "Yemen",
                        "Zambia", "Zimbabwe" ],
            number_of_people: ["1-5", "6-20", "21-100", "100+"],
            number_of_servers: ["1-5", "6-20", "21-100", "100+"],
            hasPass: Ember.computed(function() {
                return HAS_PASS;
            }),

            //
            //  Initialization
            //

            load: function() {
                // Get data from registration
                var data = JSON.parse(sessionStorage.getItem('data'));
                sessionStorage.clear();
                Mist.set('data', data);

                if (data) {
                    // Here falls the redirected user after registration
                    var promo = null;
                    var hasPromo = data.hasPromo;
                    var selectedPlan = data.selectedPlan;
                    var sendToPurchase = data.sendToPurchase;
                    promo = Mist.promo_codes[Mist.promo_codes.length - 1];

                    if (sendToPurchase) {
                        if (promo.plans.length > 1 && !selectedPlan) {
                            Ember.run.later(function() {
                                Mist.notificationController.set('msgHeader', 'Welcome to mist.io!');
                                Mist.notificationController.set('msgPart1', 'There is a discount waiting just for you. \
                                                                             Go ahead and pick the offer that suits you best!');
                                Mist.notificationController.set('msgPart4', 'When done, click the "Home" button.');
                                Mist.notificationController.showMessagebox();
                            }, 1500);
                            return;
                        } else {
                            Mist.subscriptionController.set('selectedPlan', promo.plans[0]);
                            if (selectedPlan) {
                                promo.plans.some(function(promo_plan) {
                                    if (promo_plan == selectedPlan) {
                                        Mist.subscriptionController.set('promoCode', promo.title);
                                        $('#have-promo-link').hide();
                                        return true;
                                    }
                                });
                            } else {
                                Mist.subscriptionController.set('promoCode', promo.title);
                            }
                        }
                    }
                    if (selectedPlan) {
                        if (hasPromo) {
                            promo.plans.some(function(promo_plan) {
                                if (promo_plan == selectedPlan) {
                                    Mist.subscriptionController.set('promoCode', promo.title);
                                    $('#have-promo-link').hide();
                                    return true;
                                }
                            });
                        }
                        Mist.subscriptionController.set('selectedPlan', selectedPlan);
                    }
                    if (selectedPlan || sendToPurchase) {
                        Ember.run.later(function() {
                            Mist.subscriptionController.purchase();
                        }, 1500);
                    }
                } else {
                    // Here falls the regular user that visits his account page
                }
            }.on('didInsertElement'),


            // 
            // Methods
            // 

            _selectedValue: function(el, values) {
                var selectedIndex = el.selectedIndex - 1;
                return selectedIndex > -1 ? values[selectedIndex] : null;
            },


            //
            //  Actions
            //

            actions: {

                saveDetails: function() {
                    Mist.detailsController.saveDetails();
                },

                submitPassword: function() {
                    Mist.detailsController.savePassword();
                },

                setPassword: function() {
                    Mist.ajax.POST('/forgot')
                    .success(function() {
                        Mist.notificationController.notify('An email was sent to your email account: "' + Mist.detailsController.detailsEmail +'"');
                    })
                    .error(function(message) {
                        Mist.notificationController.notify('An error occured: ' + message);
                    });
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

                submitNewCard: function() {
                    Mist.subscriptionController.startStripeTracker();
                    var token = function(res){
                        $('#please-wait h1').text('Updating');
                        $('#please-wait').popup('open');
                        Mist.ajax.POST('/card', {
                            'token': res.id
                        }).success(function(result) {
                            Mist.notificationController.notify('Card succesfully updated');
                            Mist.detailsController.set('creditCardDummy', '****-****-****-' + result);
                        }).error(function(message) {
                            Mist.notificationController.notify('Error: ' + message);
                        }).complete(function() {
                            $('#please-wait').popup('close');
                        })
                    };

                    StripeCheckout.open({
                        key:         STRIPE_PUBLIC_KEY,
                        name:        'mist.io',
                        description: 'Update credit card',
                        panelLabel:  'Update Card',
                        token:       token,
                        email:       Mist.email
                    });
                },

                rejectCancelation: function() {
                    $('#cancel-plan-popup').popup('close');
                },

                confirmCancelation: function() {
                    $('#cancel-plan-popup').popup('close');
                    Ember.run.later(function() {
                        $('#please-wait h1').text('Updating');
                        $('#please-wait').popup('open');
                        Mist.subscriptionController.cancelSubscription();
                    }, 250);
                },

                havePromoClicked: function() {
                    $('#purchase-promo-bundle').slideDown();
                    $('#have-promo-link').hide();
                },

                cancelChangePlan: function() {
                    $("#change-plan-dialog").popup('close');
                },

                confirmChangePlan: function() {
                    $("#change-plan-dialog").popup('close');
                    Mist.subscriptionController.purchase();
                },

                closeInfo: function(){
                    $('#info-popup').popup('close');
                },

                revokeSession: function(id) {
                    Mist.ajax.DELETE('/sessions', {
                         'id': id
                     })
                    .success(function() {
                        Mist.notificationController.notify('Session revoked');
                        Mist.sessionsController.removeSession(id)
                    })
                    .error(function(message) {
                        Mist.notificationController.notify('An error occured: ' + message);
                    });

                },
                revokeToken: function(id) {
                    Mist.ajax.DELETE('/tokens', {
                         'id': id
                     })
                    .success(function() {
                        Mist.notificationController.notify('Api token revoked');
                        Mist.tokensController.removeToken(id)
                    })
                    .error(function(message) {
                        Mist.notificationController.notify('An error occured: ' + message);
                    });

                },
                createToken: function() {
                    name = Mist.tokensController.newToken.name

                    Mist.ajax.POST('/tokens', {
                         'name': name
                     })
                    .success(function(result) {
                        Mist.notificationController.notify('Api token created');
                        console.log(result)
                        Mist.tokensController.newToken.set("value" , result.token);
                    })
                    .error(function(message) {
                        Mist.notificationController.notify('An error occured: ' + message);
                    });

                },

                createTokenClicked: function() {
                    $('#create-token').popup('open');
                }
            }
        });
    }
);
