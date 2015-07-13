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
            isIbmPlan: false,
            ibmMarketplaceUrl: null,


            /**
             *
             *  Initialization
             *
             */

            load: function() {

                var currentPlan = Mist.current_plan;

                // Check if this is the current plan
                if (currentPlan.title == this.title) {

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

                    if (Mist.is_ibm_user) {
                        this.set('isIbmPlan', true);
                        this.set('ibmMarketplaceUrl', Mist.ibm_marketplace_url);
                    }
                    // Check if this plan is an upgrade or a downgrade
                    // related to current plan
                    var cPlan = Mist.plansController.currentPlan;
                    this.set('isUpgrade',
                        cPlan ? cPlan.weightIndex < this.weightIndex : false);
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

            }.on('init'),


            /**
             *
             *  Methods
             *
             */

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
