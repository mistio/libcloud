define('app/models/plan', ['ember'],
    /**
     *  Plan Model
     *
     *  @returns Class
     */
    function() {
        return Ember.Object.extend({

            /**
             *  Properties
             */

            promo: null,
            started: null,
            isTrial: null,
            isUpgrade: null,
            expiration: null,
            hasExpired: null,
            isCurrentPlan: null,
            visible: false,

            /**
             *
             *  Initialization
             *
             */

            load: function() {
                Ember.run.next(this, function() {
                    var currentPlan, planWeight;

                    if (Mist.current_plan == undefined)
                        currentPlan = Mist.plansController.model[0];
                    else {
                        currentPlan = Mist.plansController.model.findBy('title', Mist.current_plan.title) || Mist.plansController.model[0];
                    }

                    // Check if this is the current plan
                    if (currentPlan.weightIndex == this.weightIndex) {
                        this.set('isCurrentPlan', true);

                        // Save current_plan information in this model
                        this.set('started', currentPlan.started);
                        this.set('isTrial', currentPlan.isTrial);
                        this.set('promo', currentPlan.promo_code);
                        this.set('expiration', currentPlan.expiration);
                        this.set('hasExpired', currentPlan.has_expired);

                        // Infrom controller that this is the current plan
                        Mist.plansController.set('currentPlan', this);
                    } else {
                        // Check if this plan is an upgrade or a downgrade
                        // related to current plan
                        this.set('isUpgrade', currentPlan.weightIndex < this.weightIndex);
                    }

                    var that = this;

                    // Check if there is an available promo code
                    Mist.promo_codes.some(function(promo) {
                        promo.plans.some(function(promo_plan) {
                            if (promo_plan == that.title) {
                                promo.notUsed = true;
                                that.set('promo', promo);
                            }
                        });
                    });
                });
            }.on('init'),


            /**
             *
             *  Methods
             *
             */

            purchase: function() {
                var plan = this;
                if (plan.weightIndex == 0) {

                    $('#cancel-plan-popup').popup('open');

                } else {
                    // User cannot manually get a promo code if he has
                    // already purchased a plan

                    if (Mist.plan_records.length) {
                        $('#have-promo-link').hide();
                        $('#purchase-promo-bundle').hide();
                    } else {
                        $('#have-promo-link').show();
                        $('#purchase-promo-bundle').hide();
                    }

                    // Check if there is an available promo code
                    if (plan.promo && plan.promo.notUsed) {
                        Mist.subscriptionController.set('promoCode', plan.promo.title);
                        $('#have-promo-link').hide();
                    } else {
                        Mist.subscriptionController.set('promoCode', null);
                    }

                    // Update popup text
                    if (Mist.plansController.currentPlan == undefined || plan.weightIndex > Mist.plansController.currentPlan.weightIndex) {
                        $('#change-plan-action').text('upgrade to another plan');
                    } else if (plan.weightIndex < Mist.plansController.currentPlan.weightIndex) {
                        $('#change-plan-action').text('downgrade to another plan');
                    } else {
                        $('#change-plan-action').text('renew your plan');
                    }

                    Mist.subscriptionController.set('selectedPlan', plan.title);
                    if (Mist.detailsController.detailsCreditCard || (plan.promo && !plan.promo.stripe_coupon_id)) {
                        $("#change-plan-dialog").popup('open');
                    } else {
                        Mist.subscriptionController.purchase();
                    }
                }
            },


            reload: function() {
                this.clear();
                this.load();
            },


            clear: function() {
                Ember.run(this, function() {
                    this.set('promo', null);
                    this.set('started', null);
                    this.set('isTrial', null);
                    this.set('isUpgrade', null);
                    this.set('expiration', null);
                    this.set('hasExpired', null);
                    this.set('isCurrentPlan', null);
                });
            },
        });
    }
);
