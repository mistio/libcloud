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
            createdTime: Ember.computed('session.created_at', function() {
                var created_at = this.get('session.created_at').split(" ").join("T") + "Z";
                return  new Date(new Date(created_at).toString()).getTimeFromNow();
            }),
            accessedTime: Ember.computed('session.last_accessed_at', function() {
                var accessed_at = this.get('session.last_accessed_at').split(" ").join("T") + "Z";
                return  new Date(new Date(accessed_at).toString()).getTimeFromNow();
            }),

            //
            // Actions
            //
            actions: {
                revokeSession: function(id) {
                    Mist.dialogController.open({
                        type: DIALOG_TYPES.YES_NO,
                        head: 'Revoke session',
                        body: [
                            {
                                paragraph: 'Are you sure you want to revoke this session?'
                            }
                        ],
                        callback: function (didConfirm) {
                            if (didConfirm) {
                                Mist.sessionsController.revokeSession(id);
                            }
                        }
                    });
                }
            }
        });
    }
)
