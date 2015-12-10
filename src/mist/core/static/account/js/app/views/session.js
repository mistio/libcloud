define('app/views/session', ['ember'],
    /**
     *  Session Item View
     *
     *  @returns Class
     */
    function () {

        'use strict';

        return App.SessionItemComponent = Ember.Component.extend({

            //
            //  Properties
            //
            layoutName: 'session',
            session: null,

            //
            // Actions
            //
            actions: {
                revokeSession: function(id) {
                    Mist.sessionsController.revokeSession(id);
                }
            }
        });
    }
)
