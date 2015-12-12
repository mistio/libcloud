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
            tagName: 'li',
            session: null,
            createdTime: Ember.computed('session.created_at', function() {
                var created_at = this.get('session.created_at').split(" ").join("T") + "Z";
                return  new Date(new Date(created_at).toString()).getTimeFromNow();
            }),
            accessedTime: Ember.computed('session.last_accessed_at', function() {
                var accessed_at = this.get('session.last_accessed_at').split(" ").join("T") + "Z";
                return  new Date(new Date(accessed_at).toString()).getTimeFromNow();
            }),
            isActive: Ember.computed('session.id', function() {
                return this.get('session.id') == this._getCookie('session.id');
            }),
            isCollapsed: true,

            _getCookie: function(cname) {
                var name = cname + "=";
                var ca = document.cookie.split(';');
                for (var i = 0; i < ca.length; i++) {
                    var c = ca[i];
                    while (c.charAt(0) == ' ') c = c.substring(1);
                    if (c.indexOf(name) == 0) return c.substring(name.length, c.length);
                }
                return "";
            },

            //
            // Actions
            //
            actions: {
                toggleCollapse: function () {
                    if (this.get('isCollapsed')) {
                        this.set('isCollapsed', false);
                        Ember.run.next(this, function () {
                            this.$('.details').slideDown();
                        });
                    } else {
                        var that = this;
                        Ember.run.next(this, function(){
                            this.$('.details').slideUp(function () {
                               that.set('isCollapsed', true);
                            });
                        });
                    }
                },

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
