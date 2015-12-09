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

                        created_at = session.created_at.split(" ").join("T")+"Z"
                        last_accessed_at = session.last_accessed_at.split(" ").join("T")+"Z"
                        session.created_at = new Date(created_at).toString()
                        session.last_accessed_at = new Date(last_accessed_at).toString()
                        session.created_at = new Date(session.created_at).getTimeFromNow()
                        session.last_accessed_at = new Date(session.last_accessed_at).getTimeFromNow()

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
