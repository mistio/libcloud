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
                    'plan': Mist.subscriptionController.selectedPlan.title,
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
                    var that = this;
                    StripeCheckout.open({
                        key:         STRIPE_PUBLIC_KEY,
                        name:        'mist.io',
                        token:       that.purchaseSubFunction,
                        address:     true,
                        currency:    'usd',
                        panelLabel:  'Checkout',
                        description: that.selectedPlan.title
                    });
                    $('#change-plan-dialog .ajax-loader').hide();
                }
            }
        });
    }
);
