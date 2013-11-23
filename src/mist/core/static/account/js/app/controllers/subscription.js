define('app/controllers/subscription', [
    'ember',
    ],
    /**
     * Subscription Controller
     *
     * @returns Class
     */
    function() {
        return Ember.Object.extend({

            promoCode: null,
            selectedPlan: null,

            cancelSubscription: function() {
                
                $('#change-plan-dialog p').text('Please wait...');
                $('#change-plan-dialog button').button('disable');
                $('#change-plan-dialog .ajax-loader').show();
                
                $.ajax({
                    url: '/account',
                    type: 'POST',
                    headers: { 'cache-control': 'no-cache' },
                    data: {'action': 'cancel_plan'},
                    success: function() {
                        location.reload();
                        $('#cancel-dialog .ajax-loader').hide();
                    },
                    error: function(jqXHR) {
                        Mist.notificationController.notify('Error: ' + jqXHR.responseText);
                        $('#cancel-dialog .ajax-loader').hide();
                    }
                });
            },

            getTrial: function(plan) {
                this.set('selectedPlan', plan);
                this.set('promoCode', 'TRIAL');
                if (!Mist.detailsController.detailsCreditCard) {
                    Mist.detailsController.set('detailsCreditCard', 1111); // Totaly random value
                }
                this.purchase();
            },

            purchaseSubFunction: function(result) {
                var payload = {
                    'token': result ? result.id : null,
                    'plan': Mist.subscriptionController.selectedPlan,
                    'promo_code': Mist.subscriptionController.promoCode
                };
                $.ajax({
                    url: '/purchase',
                    type: 'POST',
                    dataType: 'json',
                    headers: { 'cache-control': 'no-cache' },
                    data: JSON.stringify(payload),
                    success: function() {
                        location.reload();
                        $('#change-plan-dialog .ajax-loader').hide();
                    },
                    error: function(jqXHR) {
                        Mist.notificationController.notify('Error: ' + jqXHR.responseText);
                        $('#change-plan-dialog .ajax-loader').hide();
                    }
                });
            },

            purchase: function() {
                
                if (Mist.detailsController.detailsCreditCard) {
                    this.purchaseSubFunction();
                } else {
                    $('#change-plan-dialog-popup').hide();
                    
                    /*
                     *  Notify user that we wait for stripe
                     * 
                     */
                    
                    var that = this;
                    
                    // Construct description and name
                    var plan = null;
                    Mist.plans.forEach(function(mist_plan) {
                        if (mist_plan.title == that.selectedPlan) {
                            plan = mist_plan;
                        }
                    });
                    
                    var promo = null;
                    Mist.promo_codes.some(function(promo_code) {
                        if (that.promoCode == promo_code.title) {
                            promo = promo_code;
                            return true;
                        }
                    });
                    var name = 'Mist.io - ' + plan.title + ' plan';
                    var description = null;
                    if (promo) {
                        var price = plan.price.substring(plan.price.lastIndexOf('$') + 1, plan.price.lastIndexOf('/'));
                        price = Math.round(parseInt(price) * (1 - (promo.discount/100)));
                        description = 'Monitor up to ' + plan.machine_limit + 
                                      ' servers with $' + price + '/month for ' + promo.duration / 30 + 
                                      ' months. 30-day money back guarantee';
                    } else {
                        description = 'Monitor up to ' + plan.machine_limit + 
                                      ' servers with ' + plan.price + ' for ' +
                                      'months. 30-day money back guarantee';
                    }

                    StripeCheckout.open({
                        key:         STRIPE_PUBLIC_KEY,
                        name:        name,
                        token:       that.purchaseSubFunction,
                        address:     true,
                        currency:    'usd',
                        panelLabel:  'Checkout',
                        description: description,
                    });
                    $('#change-plan-dialog .ajax-loader').hide();
                }
            }
        });
    }
);
