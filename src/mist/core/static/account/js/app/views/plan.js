define('app/views/plan', ['text!app/templates/plan.html', 'ember'],
    /**
     *  Plan View
     *
     *  @returns Class
     */
    function(plan_html) {
        return Ember.View.extend({

            /**
             *  Properties
             */

            plan: null,
            template: Ember.Handlebars.compile(plan_html),


            /**
             *
             *  Calculated Properties
             *
             */

            priceText: function() {
                return this.plan.price != null ? '$' + this.plan.price + '/month' : ''; 
            }.property('plan.price'),


            discountedPriceText: function() {
                if (this.plan.promo) {
                    var newPrice = Math.round(this.plan.price * (1 - (this.plan.promo.discount/100)));
                    return '$' +  newPrice + '/month';
                } 
                return '';
            }.property('plan.promo'),


            expirationDate: function() {
                if (this.plan.expiration) {
                    var d = new Date(this.plan.expiration * 1000);
                    return d.getDate() + "/" + (d.getMonth() + 1) + "/" + d.getFullYear();
                }
                return '';
            }.property('plan.expiration'),


            /**
             *
             *  Methods
             *
             */

            renderButton: function() {
                var elementId = this.elementId;
                $('#' + elementId + ' .plan').fadeOut(10);
                Ember.run.later(function() {
                    $('.purchase-btn').parent().parent().trigger('create');
                    $('#' + elementId + ' .plan').fadeIn();
                }, 300);
            }.on('didInsertElement'),


            /**
             *
             *  Actions
             *
             */

            actions: {


                purchaseClicked: function() {

                    var plan = this.plan;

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
                        if (plan.weightIndex > Mist.plansController.currentPlan.weightIndex) {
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

                infoClicked: function() {
                    $('#info-popup').popup('open');
                }
            },


            /**
             *
             *  Observers
             *
             */

            buttonFactorsObserver: function() {
                Ember.run.once(this, 'renderButton');
            }.observes('plan', 'plan.promo', 'plan.isUpgrade', 'plan.isCurrentPlan', 'plan.expiration')
        });
    }
);
