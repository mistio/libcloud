define('app/controllers/plans', ['app/models/plan', 'ember'],
    /**
     *  Plans Controller
     *
     *  @returns Class
     */
    function(Plan) {
        return Ember.Object.extend({

            content: [],

            load: function() {
                var that = this;
                Mist.plans.forEach(function(plan) {
                    that.content.push(Plan.create(plan));
                });
            }.on('init')
        });
    }
);
