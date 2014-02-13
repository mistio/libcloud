define('app/views/home', [
    'text!app/templates/home.html', 'ember'],
    /**
     *
     * Home View
     *
     * @returns Class
     */
    function(home_html) {
        return Ember.View.extend({

            template: Ember.Handlebars.compile(home_html),


            didInsertElement: function() {

                // Get data from registration
                var data = JSON.parse(sessionStorage.getItem('data'));
                sessionStorage.clear();
                Mist.set('data', data);

                if (data) {

                    // Here falls the redirected user after registration
                    this.renderPage(true);
    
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
                    Ember.run.next(this, function() {
                        this.renderPage();
                    });
                }
            },


            renderPage: function(onlyOffers) {

                var detCtrl = Mist.detailsController;
                $('#details-country').val(detCtrl.detailsBusinessLocation);
                $('#details-num-of-people').val(detCtrl.detailsNumOfPeople);
                $('#details-num-of-servers').val(detCtrl.detailsNumOfServers);
                this.handleDropDowns();
            },

            handleDropDowns: function() {
                $('#details-country').off('change');
                $('#details-num-of-people').off('change');
                $('#details-num-of-servers').off('change');

                $('#details-country').on('change', function(event) {
                    Mist.detailsController.set('detailsBusinessLocation', event.target.value);
                });
                $('#details-num-of-people').on('change', function(event) {
                    Mist.detailsController.set('detailsNumOfPeople', event.target.value);
                });
                $('#details-num-of-servers').on('change', function(event) {
                    Mist.detailsController.set('detailsNumOfServers', event.target.value);
                });
            },


            /**
             *
             *  Actions
             *
             */

            actions: {


                changePasswordClicked: function(){
                    $("#change-password-dialog").popup('open');
                },


                saveDetails: function() {
                    Mist.detailsController.saveDetails();
                },


                submitNewCard: function() {
                    $('#change-plan-dialog .ajax-loader').show();
                    var token = function(res){
                        
                        $('div.pending-plan h1').text('Updating card details');
                        $('div.pending-plan').show();
                        
                        var payload = {
                            "token": res.id
                        };
                        $.ajax({
                            url: '/card',
                            type: "POST",
                            dataType: "json",
                            headers: { "cache-control": "no-cache" },
                            data: JSON.stringify(payload),
                            success: function(result) {
                                $('div.pending-plan').hide();
                                $('#change-plan-dialog .ajax-loader').hide();
                                Mist.notificationController.notify('Card succesfully updated');
                                $('#current-card').val('****-****-****-' + result);
                            },
                            error: function(jqXHR, textstate, errorThrown){
                                $('div.pending-plan').hide();
                                $('#change-plan-dialog .ajax-loader').hide();
                                Mist.notificationController.notify('Error: ' + jqXHR['responseText']);
                            }
                        });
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


                closePasswordDialog: function() {
                    $('#current-password').val('');
                    $('#new-password').val('');
                    $('#repeat-password').val('');
                    $('#change-password-dialog').popup('close');
                },


                submitPassword: function(){
                    if (!($('#current-password').val() && $('#new-password').val() && $('#repeat-password').val())) {
                        Mist.notificationController.notify('Error: Password is empty');
                        $('#current-password').focus();
                    } else if ($('#new-password').val() !== $('#repeat-password').val()) {
                        Mist.notificationController.notify('Error: Passwords do not mach');
                        $('#new-password').focus();
                    } else if ($('#new-password').val().length < 6) {
                        Mist.notificationController.notify('Error: Password too short');
                        $('#new-password').focus();
                    } else if (((!($('#new-password').val().match(/([0-9])/))) && (!($('#new-password').val().match(/([!,%,&,@,#,$,^,*,?,_,~])/)))) || (!($('#new-password').val().match(/([a-zA-Z])/)))) {
                        Mist.notificationController.notify('Error: Password should have at least one special character or number and a letter');
                        $('#new-password').focus();
                    } else {
                        $('#change-password-dialog .ajax-loader').show();
                        $('#change-password-ok').addClass('ui-disabled');
                        var payload = {
                            "action": 'update_password',
                            "current_password": $('#current-password').val(),
                            "password": $('#new-password').val()
                        };
                        $.ajax({
                            url: '/account',
                            type: "POST",
                            dataType: "json",
                            headers: { "cache-control": "no-cache" },
                            data: JSON.stringify(payload),
                            success: function(result) {
                                $('#change-password-dialog .ajax-loader').hide();
                                $('#change-password-ok').removeClass('ui-disabled');
                                $('#current-password').val('');
                                $('#new-password').val('');
                                $('#repeat-password').val('');
                                $('#change-password-dialog').popup('close');
                            },
                            error: function(jqXHR, textstate, errorThrown){
                                Mist.notificationController.notify('Error: ' + jqXHR['responseText']);
                                $('#change-password-dialog .ajax-loader').hide();
                                $('#change-password-ok').removeClass('ui-disabled');
                            }
                        });
                     }
                },


                rejectCancelation: function() {
                    $('#cancel-plan-popup').popup('close');
                },


                confirmCancelation: function() {
                    $('#cancel-plan-popup.ajax-loader').show();
                    Mist.subscriptionController.cancelSubscription();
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
                    $('#contact-info').popup('close');
                }
            }
        });
    }
);
