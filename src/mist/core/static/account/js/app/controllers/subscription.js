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
                $('#cancel-dialog .ajax-loader').show();
                $('#cancel-dialog button').button('disable');
                var payload = {
                    'action': 'cancel_plan'
                };
                $.ajax({
                    url: '/account',
                    type: 'POST',
                    contentType: 'application/json',
                    dataType: 'json',
                    headers: { 'cache-control': 'no-cache' },
                    data: JSON.stringify(payload),
                    success: function(result) {
                        var d = new Date(result['expiration']*1000);
                        var curr_date = d.getDate();
                        var curr_month = d.getMonth() + 1; //Months are zero based
                        var curr_year = d.getFullYear();
                        var prettyDate = curr_date + "/" + curr_month + "/" + curr_year;
                        $('tr.' + Mist.current_plan['title'] + ' td.name').text(Mist.current_plan['title'] + ' (expires on ' + prettyDate +')');
                        Mist.current_plan = result;
                        $('#cancel-dialog .ajax-loader').hide();
                        $('#cancel-dialog button').button('enable');
                        $('a.account-plan span.ui-btn-text').text('Upgrade');
                        $('a.Free span.ui-btn-text').text('Your plan');
                        $('a.Free').addClass('ui-disabled');
                        $('#cancel-dialog').popup('close');
                        location.reload(); 
                    },
                    error: function(jqXHR, textstate, errorThrown){
                        $('#cancel-dialog button').button('enable');
                        $('#cancel-dialog .ajax-loader').hide();
                        Mist.notificationController.notify('Error: ' + jqXHR.responseText);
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

            purchaseSubFunction: function(res) {
                var payload = {
                    'token': res ? res.id : null,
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
                    },
                    error: function(jqXHR){
                        $('#change-plan-dialog').popup('close');
                        $('div.pending-plan').hide();
                        Mist.notificationController.notify('Error: ' + jqXHR.responseText);
                        $('#payment-form').find('#submit-card').removeClass('ui-disabled');
                    }
                });
            },

            purchase: function() {
                
                if (!Mist.detailsController.allDetailsSubmited()) {
                    Mist.notificationController.notify('Please provide your account details');
                    return;
                }

                var that = this;
                if (Mist.detailsController.detailsCreditCard) {
                    this.purchaseSubFunction();
                    return;
                }
                
                var that = this;
                StripeCheckout.open({
                    key:         STRIPE_PUBLIC_KEY,
                    address:     true,
                    amount:      that.selectedPlan.price.split('$')[0] * 100,
                    currency:    'usd',
                    name:        'mist.io',
                    description: that.selectedPlan.title,
                    panelLabel:  'Checkout',
                    token:       that.purchaseSubFunction
                });
            }
        });
    }
);
