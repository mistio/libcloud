define('app/controllers/sessions', ['app/models/session', 'ember'],
    /**
     *  Plans Controller
     *
     *  @returns Class
     */
    function(Token) {
        return Ember.Object.extend({

            model: [],

            load: function() {

                var that = this;

                // Creating the plans into an ember.run.next loop
                // because the models' init function needs to access
                // the plansController
                Ember.run.next(function() {
                    Mist.sessions.forEach(function(session, index) {
                        session.weightIndex = index;
                        that.model.pushObject(session);
                    });
                });

            }.on('init'),

            reload: function() {
                this.set('model', []);
                this.load();
            },

            removeSession: function(id) {
                Mist.sessions = Mist.sessions.rejectBy("id",id)
                this.reload()
            }
        });
    }
);
