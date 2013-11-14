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
                    Mist.detailsController.set('detailsCreditCard', 1111);
                }
                this.purchase();
            },

            purchase: function() {
                
                if (!Mist.detailsController.allDetailsSubmited()) {
                    Mist.notificationController.notify('Please provide your account details');
                    return;
                }
                
                var that = this;
                if (Mist.detailsController.detailsCreditCard) {
                    
                    $('#change-plan-dialog .ajax-loader').show();
                    $('#change-plan-dialog button').button('disable');
                    
                    var payload = {
                        'plan': this.selectedPlan.title,
                        'promo_code': this.promoCode,
                    };
                    
                    $.ajax({
                        url: '/purchase',
                        type: 'POST',
                        dataType: 'json',
                        headers: { 'cache-control': 'no-cache' },
                        data: JSON.stringify(payload),
                        success: function(result) {
                            $('#change-plan-dialog .ajax-loader').hide();
                            $('#change-plan-dialog').popup('close');
                            //that.updatePlanUI(plan);
                            $('#change-plan-dialog button').button('enable');
                            Mist.set('current_plan', result);
                            location.reload(); 
                        },
                        error: function(jqXHR, textstate, errorThrown){
                            $('#change-plan-dialog .ajax-loader').hide();
                            $("#change-plan-dialog").popup('close');
                            $('div.pending-plan').hide();
                            $('#change-plan-dialog button').button('enable');
                            Mist.notificationController.notify('Error purchasing plan: ' + jqXHR.responseText);
                            $('#payment-form').find('#submit-card').removeClass('ui-disabled');
                        }
                    });
                } else {
                    var that = this;
                    var token = function(res){
                        $('div.pending-plan h1').text('Updating plan');
                        $('div.pending-plan').show();
                        
                        var payload = {
                            'token': res.id,
                            'plan': that.selectedPlan.title,
                            'promo_code': that.promoCode
                        };
                        $.ajax({
                            url: '/purchase',
                            type: 'POST',
                            dataType: 'json',
                            headers: { 'cache-control': 'no-cache' },
                            data: JSON.stringify(payload),
                            success: function(result) {
                             $('#change-plan-dialog').popup('close');
                                //that.updatePlanUI(plan);
                                Mist.set('current_plan', result);
                                location.reload(); 
                            },
                            error: function(jqXHR, textstate, errorThrown){
                                $('#change-plan-dialog').popup('close');
                                $('div.pending-plan').hide();
                                Mist.notificationController.notify('Error: ' + jqXHR.responseText);
                                $('#payment-form').find('#submit-card').removeClass('ui-disabled');
                            }
                        });
                    };
                    StripeCheckout.open({
                        key:         STRIPE_PUBLIC_KEY,
                        address:     true,
                        amount:      that.selectedPlan.price.split('$')[0] * 100,
                        currency:    'usd',
                        name:        'mist.io',
                        description: that.selectedPlan.title,
                        panelLabel:  'Checkout',
                        token:       token
                    });
                }
            }
        });
    }
);
