define('app/controllers/subscription', ['app/models/plan_record', 'ember'],
    /**
     *  Subscription Controller
     *
     *  @returns Class
     */
    function(PlanRecord) {
        return Ember.Object.extend({

            model: [],
            promoCode: null,
            selectedPlan: null,

            load: function() {
                var that = this;
                Mist.plan_records.forEach(function(planRecord) {
                    that.model.pushObject(PlanRecord.create(planRecord));
                });
            }.on('init'),

            reload: function() {
                this.set('model', []);
                this.load();
            },

            cancelSubscription: function(callback) {
                $('#please-wait h1').text('Updating');
                $('#please-wait').popup('open');
                Mist.ajax.POST('/account', {
                    'action': 'cancel_plan'
                }).success(function(result) {
                    Mist.set('plan_records', result.user_plans);
                    Mist.set('promo_codes', result.promo_codes);
                    Mist.set('current_plan', result.current_plan);
                    Mist.subscriptionController.reload();
                    Mist.plansController.reload();
                }).error(function(message) {
                    Mist.notificationController.notify('Error: ' + message);
                }).complete(function() {
                    $('#please-wait').popup('close');
                });
            },

            purchaseSubFunction: function(result) {
                $('#please-wait h1').text('Updating');
                Ember.run.later(function() {
                    $('#please-wait').popup('open');
                }, 300);
                Mist.subscriptionController.set('didPurchase', true);
                Mist.ajax.POST('/purchase', {
                    'token': result ? result.id : null,
                    'plan': Mist.subscriptionController.selectedPlan,
                    'promo_code': Mist.subscriptionController.promoCode
                }).success(function(result) {
                    Mist.set('plan_records', result.user_plans);
                    Mist.set('promo_codes', result.promo_codes);
                    Mist.set('current_plan', result.current_plan);
                    Mist.subscriptionController.reload();
                    Mist.plansController.reload();
                }).error(function(message) {
                    Mist.notificationController.notify('Error: ' + message);
                }).complete(function() {
                    Ember.run.later(function() {
                        $('#please-wait').popup('close');
                    }, 300);
                });
            },

            purchase: function() {

                var plan = Mist.plansController.getPlan(this.selectedPlan);

                if (Mist.detailsController.detailsCreditCard || (plan && plan.promo && !plan.promo.stripe_coupon_id)) {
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
                    var name = 'Manage up to ' + plan.manage_limit + ' servers';
                    var description = '30-day money back guarantee';
                    var price = plan.price;

                    if (promo) {
                        price = Math.round(parseInt(plan.price) * (1 - (promo.discount/100)));
                    }
                    price *= 100;

                    StripeCheckout.open({
                        key:         STRIPE_PUBLIC_KEY,
                        name:        name,
                        token:       that.purchaseSubFunction,
                        address:     true,
                        currency:    'usd',
                        //image:       '/resources/logo_splash.png', // looks bad
                        amount:      price,
                        panelLabel:  'Checkout',
                        description: description,
                        email:       Mist.email
                    });
                }
            },


            /**
             *  This is a way of tracking stripe
             *  checkout form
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
                    }, 3000);
                }
                function stripeDissappeared() {
                    // Check if user purchased
                    if (Mist.data) {
                        Ember.run.later(function() {
                            /*if (!Mist.subscriptionController.didPurchase && (Mist.data.selectedPlan || Mist.data.sendToPurchase)) {
                                Mist.notificationController.set('msgHeader', 'Second thoughts ?');
                                Mist.notificationController.set('msgPart1', 'So it seems like you didn\'t want to get that plan yet.');
                                Mist.notificationController.set('msgPart2', 'It\'s ok! We will give you a free 15-day trial to get a \
                                                                             taste of our monitoring services!');
                                Mist.notificationController.set('msgCallback', function() {location.reload();});
                                Mist.notificationController.showMessagebox();
                            }*/
                            if (Mist.subscriptionController.didPurchase)
                                sessionStorage.clear();
                        }, 500);
                    }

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
