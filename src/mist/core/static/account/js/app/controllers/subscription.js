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
                $('#please-wait h1').text('Updating');
                $('#please-wait').popup('open');
                $.ajax({
                    url: '/account',
                    type: 'POST',
                    headers: {'cache-control': 'no-cache'},
                    data: {'action': 'cancel_plan'},
                    success: function() {
                        location.reload();
                    },
                    error: function(jqXHR) {
                        Mist.notificationController.notify('Error: ' + jqXHR.responseText);
                        $('#please-wait').popup('close');
                    }
                });
            },

            purchaseSubFunction: function(result) {
                $('#please-wait h1').text('Updating');
                $('#please-wait').popup('open');
                Mist.subscriptionController.set('didPurchase', true);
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
                    },
                    error: function(jqXHR) {
                        Mist.notificationController.notify('Error: ' + jqXHR.responseText);
                        $('#please-wait').popup('close');
                    }
                });
            },
            
            purchase: function() {
                
                if (Mist.detailsController.detailsCreditCard) {
                    this.purchaseSubFunction();
                } else {
                    Mist.subscriptionController.set('didPurchase', false);
                    this.startStripeTracker();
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
                    var price = null;
                    if (promo) {
                        price = plan.price.substring(plan.price.lastIndexOf('$') + 1, plan.price.lastIndexOf('/'));
                        price = Math.round(parseInt(price) * (1 - (promo.discount/100)));
                        description = 'Monitor up to ' + plan.machine_limit + 
                                      ' servers with $' + price + '/month for ' + promo.duration / 30 + 
                                      ' months. 30-day money back guarantee';
                    } else {
                        description = 'Monitor up to ' + plan.machine_limit + 
                                      ' servers with ' + plan.price + ' for ' +
                                      'months. 30-day money back guarantee';
                        price = plan.price;
                    }

                    StripeCheckout.open({
                        key:         STRIPE_PUBLIC_KEY,
                        name:        name,
                        token:       that.purchaseSubFunction,
                        address:     true,
                        currency:    'usd',
                        //image:       '/logo_splash.png',
                        amount:      price,
                        panelLabel:  'Checkout',
                        description: description,
                        email:       Mist.email,
                    });
                }
            },


            /**
             *  This is a way of tracking stripe
             *  checkout form because these lazy-ass
             *  bitches just can't fire up some
             *  fucking events! These duchebags also
             *  leave their shity form sitting there on
             *  our client's browser when it's closed
             *  and a new iframe is generated when the
             *  StripeCheckout.open is called. So I will
             *  just dispose it manually!
             */         
            startStripeTracker: function() {
                
                $('#please-wait').popup('open');
                waitForStripeToAppear();

                function waitForStripeToAppear() {
                    Ember.run.later(this, function() {
                        isStripeThere(stripeAppeared, waitForStripeToAppear);
                    }, 1000);
                }
                function waitForStripeToDissappear() {
                    Ember.run.later(this, function() {
                        isStripeThere(waitForStripeToDissappear, stripeDissappeared);
                    }, 1000);
                }
                function stripeAppeared() {
                    // Close background dialog
                    Ember.run.later(function() {
                        $('#please-wait').popup('close');
                        waitForStripeToDissappear();
                    }, 2000);
                }
                function stripeDissappeared() {
                    // Check if user purchased
                    Ember.run.later(function() {
                        if (!Mist.subscriptionController.didPurchase && (Mist.data.selectedPlan || Mist.data.sendToPurchase)) {
                            Mist.notificationController.set('msgHeader', 'Second thoughts ?');
                            Mist.notificationController.set('msgPart1', 'So it seems like you didn\'t want to get that plan yet.');
                            Mist.notificationController.set('msgPart2', 'It\'s ok! We will give you a free 15-day trial to get a \
                                                                         taste of our monitoring services!');
                            Mist.notificationController.set('msgCallback', function() {location.reload();});
                            Mist.notificationController.showMessagebox();
                        }
                    }, 500);
                    
                    // Dispose old stripe iframe
                    $('.stripe_checkout_app').remove();
                }
                function isStripeThere(yes, no) {
                    $('.stripe_checkout_app').css('display') != 'none' ? yes() : no();
                }
            }
        });
    }
);
