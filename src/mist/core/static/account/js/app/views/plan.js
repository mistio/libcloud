define('app/views/plan', ['app/views/templated'],
    /**
     *  Plan View
     *
     *  @returns Class
     */
    function(TemplatedView) {
        return App.PlanView = TemplatedView.extend({

            /**
             *  Properties
             */

            templateName: 'plan',
            classNames: ['plan'],
            classNameBindings: ['isVisible:visible:hidden', 'isCurrent:current'],
            plan: null,

            /**
             *
             *  Calculated Properties
             *
             */

            isCurrent: Ember.computed('plan.isCurrentPlan', function() {
                return this.get('plan.isCurrentPlan');
            }),

            isVisible: Ember.computed('plan.visible', function() {
                return this.get('plan.visible');
            }),

            priceText: function() {
                return this.plan.price != null ? '$' + this.plan.price + '/month' : 'Contact us';
            }.property('plan.price'),


            discountedPriceText: function() {
                if (this.plan.promo) {
                    var newPrice = Math.round(this.plan.price * (1 - (this.plan.promo.discount / 100)));
                    return '$' + newPrice + '/month';
                }
                return '';
            }.property('plan.promo'),


            expirationDate: function() {
                if (this.plan.expiration) {
                    var d = new Date(this.plan.expiration * 1000);
                    return d.getMonthName() + " " + d.getDate() + ", " + d.getFullYear();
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
                    $('.purchase-btn').parent().parent().enhanceWithin();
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
                    this.plan.purchase();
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
