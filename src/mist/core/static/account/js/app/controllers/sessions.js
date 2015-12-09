define('app/controllers/sessions', ['ember'],
    /**
     *  Sessions Controller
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
                console.log(that)
                Ember.run.next(function() {
                    Mist.sessions.forEach(function(session, index) {
                        session.weightIndex = index;
                        // fix firefox date handling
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
