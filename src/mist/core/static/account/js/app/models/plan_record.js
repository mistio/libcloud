define('app/models/plan_record', ['ember'],
    /**
     *  Plan Record Model
     *
     *  @returns Class
     */
    function() {
        return Ember.Object.extend({

            /**
             *  Properties
             */

            plan: null,
            time: null,
            title: null,
            action: null,
            isStart: null,

            load: function() {

                // Get plan model
                this.set('plan', Mist.plansController.getPlan(this.title));

                this.set('isStart', this.action == 'started');
                this.set('planAction', this.action);

                var date = new Date(this.time * 1000);
                this.set('date', Mist.getMonthName(date) + ' ' + date.getDate() + ', ' + date.getFullYear());

            }.on('init')

        });
    }
);
