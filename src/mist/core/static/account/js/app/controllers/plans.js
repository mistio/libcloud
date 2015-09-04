define('app/controllers/plans', ['app/models/plan', 'ember'],
    /**
     *  Plans Controller
     *
     *  @returns Class
     */
    function(Plan) {
        return Ember.Object.extend({

            model: [],

            load: function() {

                var that = this;

                // Creating the plans into an ember.run.next loop
                // because the models' init function needs to access
                // the plansController
                Ember.run.next(function() {
                    Mist.plans.forEach(function(plan, index) {
                        plan.weightIndex = index;
                        that.model.pushObject(Plan.create(plan));
                    });
                });

            }.on('init'),

            reload: function() {
                this.set('model', []);
                this.load();
            },

            getPlan: function(title) {
                return this.model.findBy('title', title);
            }
        });
    }
);
