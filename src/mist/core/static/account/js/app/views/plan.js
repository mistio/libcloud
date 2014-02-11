define('app/views/plan', ['text!app/templates/plan.html', 'ember'],
    /**
     *  Plan View
     *
     *  @returns Class
     */
    function(plan_html) {
        return Ember.View.extend({

            plan: null,
            template: Ember.Handlebars.compile(plan_html),

            load: function() {

                var plan = this.plan;
                var currentPlan = Mist.current_plan;

                // Check if this is the current plan
                if (currentPlan.title == plan.title) {

                    // Save current_plan information in this model
                    plan.set('started', currentPlan.started);
                    plan.set('isTrial', currentPlan.isTrial);
                    plan.set('promo', currentPlan.promo_code);
                    plan.set('expiration', currentPlan.expiration);
                    plan.set('hasExpired', currentPlan.has_expired);
                }

            }.on('didInsertElement'),

        });
    }
);
