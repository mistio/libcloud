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

            gravatarURL: 'https://www.gravatar.com/avatar/'+md5(EMAIL)+'?d=blank&s=40',
            logout: true,
            mon_count: MON_COUNT,
            allowed_machines: 0,
            selected_plan: [],


            didInsertElement: function() {
                Ember.run.next(this, function() {
                    this.renderPage();
                });
                
                // Call stripe if user registered with a sendToPurchase promo code
                var promo = Mist.promo_codes[Mist.promo_codes.length - 1];
                if (promo && promo.send_to_purchase) {
                    Mist.subscriptionController.set('promoCode', promo.title);
                    Mist.subscriptionController.set('selectedPlan', promo.plans[0]);
                    Mist.subscriptionController.purchase();
                }
            },

            renderPage: function() {
                
                /*
                *  Account details
                */
                
                if (Mist.detailsController.detailsBusinessLocation) {
                    $('#details-country').val(Mist.detailsController.detailsBusinessLocation);
                }
                if (Mist.detailsController.detailsNumOfPeople) {
                    $('#details-num-of-people').val(Mist.detailsController.detailsNumOfPeople);
                }
                if (Mist.detailsController.detailsNumOfServers) {
                    $('#details-num-of-servers').val(Mist.detailsController.detailsNumOfServers);
                }
                this.handleDropDowns();
                
                /*
                *  Billing
                */
                
                // Show current plan
                
                $('.' + Mist.current_plan.title + ' .purchase-btn').text('Your plan').addClass('ui-disabled');
                
                // TODO: pick which is worse and comment it out
                $('.' + Mist.current_plan.title + ' > table').addClass('current-plan');
                $('.' + Mist.current_plan.title).addClass('current-plan');

                //Enterprise Button is 'Info' and triggers a pop-up with contact info
                $('.Enterprise .purchase-btn').text('Info').attr('data-theme', 'b');

                // Rename purchase buttons
                
                if (Mist.current_plan.title == 'Enterprise') {
                    $('.Free .purchase-btn').text('Downgrade').attr('data-theme', 'c');
                    $('.Basic .purchase-btn').text('Downgrade').attr('data-theme', 'c');
                    $('.Startup .purchase-btn').text('Downgrade').attr('data-theme', 'c');
                } else if (Mist.current_plan.title == 'Startup') {
                    $('.Free .purchase-btn').text('Downgrade').attr('data-theme', 'c');
                    $('.Basic .purchase-btn').text('Downgrade').attr('data-theme', 'c');
                } else if (Mist.current_plan.title == 'Basic') {
                    $('.Free .purchase-btn').text('Downgrade').attr('data-theme', 'c');
                }
                
                // Configure trial button
                
                Mist.promo_codes.some(function(promo) {
                    if (promo.title == 'TRIAL') {
                        $('.trial-row').show();
                        return true;
                    }
                });
                
                // Inform user about plan expiration
                
                if (Mist.current_plan.expiration) {
                    var d = new Date(Mist.current_plan.expiration*1000);
                    var prettyDate = d.getDate() + "/" + (d.getMonth() + 1) + "/" + d.getFullYear();
                    $('.' + Mist.current_plan.title + ' .expiration-row div').text('expires on ' + prettyDate);
                    $('.expiration-row').show();
                    $('.Free .purchase-btn').addClass('ui-disabled');
                    $('.' + Mist.current_plan.title + ' .purchase-btn').removeClass('ui-disabled').text('Renew');
                }
                
                // Show available promo codes (MINDFUCK WARNING)
                
                if (Mist.current_plan.promo_code && Mist.current_plan.promo_code.title == 'TRIAL' && Mist.current_plan.title == 'Startup') {
                    // If user is in trial, let him purchase plan
                    $('.' + Mist.current_plan.title + ' .title-area').text(Mist.current_plan.title + ' (trial)');
                    $('.' + Mist.current_plan.title + ' .purchase-btn').text('Get it!').removeClass('ui-disabled');
                }
                if (Mist.current_plan.promo_code) {
                    // If user is using a promo code inform him about the new price
                    var plan = '';
                    Mist.plans.some(function(mist_plan) {
                        if (mist_plan.title == Mist.current_plan.title) {
                            plan = mist_plan;
                            return true;
                        }
                    });
                    var promo = Mist.current_plan.promo_code;
                    var price = plan.price.substring(plan.price.lastIndexOf('$') + 1, plan.price.lastIndexOf('/'));
                    var newPrice = Math.round(parseInt(price) * (1 - (promo.discount/100)));
                    var newHTML = '<strike>' + plan.price + '</strike><br />$' + newPrice + '/month';
                    $('.discount-row').show();
                    $('.' + plan.title + ' .plan-body td').eq(0).html(newHTML);
                    $('.' + plan.title + ' .discount-row div').text(promo.description);
                }
                if (Mist.promo_codes) {
                    // If user has been assigned a promo code inform him about the new price
                    Mist.promo_codes.forEach(function(promo) {
                        var plan = null;
                        if (promo.title == 'TRIAL') {
                            return;
                        }
                        promo.plans.some(function(promo_plan) {
                            Mist.plans.some(function(mist_plan) {
                                if (mist_plan.title == promo_plan) {
                                    plan = mist_plan;
                                    return true;
                                }
                            });
                            if (plan) {
                                return true;
                            }
                        });
                        if (!plan) {
                            return;
                        }
                        var price = plan.price.substring(plan.price.lastIndexOf('$') + 1, plan.price.lastIndexOf('/'));
                        var newPrice = Math.round(parseInt(price) * (1 - (promo.discount/100)));
                        var newHTML = '<strike>' + plan.price + '</strike><br />$' + newPrice + '/month';
                        $('.discount-row').show();
                        $('.' + plan.title + ' .plan-body td').eq(0).html(newHTML);
                        $('.' + plan.title + ' .discount-row div').text(promo.description);
                        $('.' + plan.title + ' .purchase-btn').removeClass('ui-disabled').text('Get offer!');
                    });
                }
                
                /*
                *  Invoice and payments
                */
               
                /*
                *  Subscription history
                */
                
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

            confirmCancelation: function() {
                $('#cancel-dialog .ajax-loader').show();
                Mist.subscriptionController.cancelSubscription();
            },

            rejectCancelation: function() {
                $('#cancel-dialog').popup('close');
            },

            getFreePlanClicked: function() {
                $('#cancel-dialog').popup('open');
            },

            openUserDialog: function() {
                $("#user-dialog").popup('option', 'positionTo', '#me-btn').popup('open');
            },

            closePasswordDialog: function() {
                $('#current-password').val('');
                $('#new-password').val('');
                $('#repeat-password').val('');
                $('#change-password-dialog').popup('close');
            },

            changePasswordClicked: function(){
                $("#change-password-dialog").popup('open');
            },

            openCardDialog: function(){
                $("#change-card-dialog").popup('option', 'positionTo', '#change-card').popup("open", {transition: 'pop'});
            },
            
            havePromoClicked: function() {
                $('#purchase-promo-bundle').slideDown();
                $('#have-promo-link').hide();
            },
            
            closeCardDialog: function() {
                $("#change-card-dialog").popup('close');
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
                    token:       token
                });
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

            saveDetails: function() {
                Mist.detailsController.saveDetails();
            },

            tryItClicked: function(plan) {
                Mist.subscriptionController.getTrial(plan);
            },

            purchaseClicked: function(plan) {
                if (plan.title == 'Free') {
                    $('#cancel-dialog').popup('open');
                } else if (plan.title == 'Enterprise') {
                    $('#contact-info').popup('open');
                } else {
                    
                    // User cannot manually get a promo code if he has
                    // already purchased a plan
                    
                    if (Mist.user_plans.length) {
                        $('#have-promo-link').hide();
                        $('#purchase-promo-bundle').hide();
                    } else {
                        $('#have-promo-link').show();
                        $('#purchase-promo-bundle').hide();
                    }
                    
                    // Check if there is an available promo code
                    Mist.subscriptionController.set('promoCode', null);
                    Mist.promo_codes.forEach(function(promo) {
                        promo.plans.some(function(promo_plan) {
                            if (promo_plan == plan.title) {
                                Mist.subscriptionController.set('promoCode', promo.title);
                                $('#have-promo-link').hide();
                                return true;
                            }
                        });
                    });
                    
                    Mist.subscriptionController.set('selectedPlan', plan.title);
                    if (Mist.current_plan.title == "Enterprise" && (plan.title == "Startup" || plan.title == "Basic")) {
                        $('#change-plan-action').text('downgrade');
                    } else if (Mist.current_plan.title == "Startup" && plan.title == "Basic") {
                        $('#change-plan-action').text('downgrade');
                    } else {
                        $('#change-plan-action').text('upgrade');
                    }
                    
                    if (Mist.detailsController.detailsCreditCard) {
                        $("#change-plan-dialog").popup('open');
                    } else {
                        Mist.subscriptionController.purchase();
                    }
                }
            },

            cancelChangePlan: function() {
                $("#change-plan-dialog").popup('close');
            },

            confirmChangePlan: function() {
                $('#change-plan-dialog .ajax-loader').show();
                Mist.subscriptionController.purchase();
            },

            updatePlanUI: function(plan) {
                $('tr.Basic td.name').text('Basic');
                $('tr.Startup td.name').text('Startup');
                $('tr.Enterprise td.name').text('Enterprise');
                $('#payment-form').find('#submit-card').removeClass('ui-disabled');
                $('#subscription-plans tr.' + plan.title + ' .ajax-loader').hide();
                $('tr.current-plan a').removeClass('ui-disabled');
                $('tr.current-plan').removeClass('current-plan');
                $('tr.' + plan.title).addClass('current-plan');
                $('tr.' + plan.title + ' td.name').text(plan.title);
                $('a.account-plan').show();
                $('a.account-trial').hide();
                $('a.' + plan.title + ' span.ui-btn-text').text('Your plan');
                $('a.' + plan.title).addClass('ui-disabled');
                $('div.pending-plan').hide();
                $('a.Free span.ui-btn-text').text('Downgrade');
                $('a.Free').removeClass('ui-disabled');
                if (plan.title == 'Enterprise') {
                    $('a.Basic span.ui-btn-text').text('Downgrade');
                    $('a.Startup span.ui-btn-text').text('Downgrade');
                } else if (plan.title == 'Startup') {
                    $('a.Basic span.ui-btn-text').text('Downgrade');
                    $('a.Enterprise span.ui-btn-text').text('Upgrade');
                } else if (plan.title == 'Basic') {
                    $('a.Startup span.ui-btn-text').text('Upgrade');
                    $('a.Enterprise span.ui-btn-text').text('Upgrade');
                }
            },

            closeInfo: function(){
                $('#contact-info').popup('close');
            }
        });
    }
);
