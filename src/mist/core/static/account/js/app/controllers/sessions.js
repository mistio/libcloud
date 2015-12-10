define('app/controllers/sessions', ['ember'],
    /**
     *  Plans Controller
     *
     *  @returns Class
     */
    function() {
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


            removeSession: function(id) {
                this.set('model',this.model.rejectBy("id",id))
            },

            revokeSession: function(id) {
                Mist.ajax.DELETE('/sessions', {
                     'id': id
                 })
                .success(function() {
                    Mist.notificationController.notify('Session revoked');
                    Mist.sessionsController.removeSession(id)
                })
                .error(function(message) {
                    Mist.notificationController.notify('An error occured: ' + message);
                });

            }
        });
    }
);
