define('app/views/token', ['ember'],
    /**
     *  Token Item View
     *
     *  @returns Class
     */
    function () {

        'use strict';

        return App.TokenItemComponent = Ember.Component.extend({

            //
            //  Properties
            //
            layoutName: 'token',
            token: null,
            createdTime: Ember.computed('token.created_at', function() {
                var created_at = this.get('token.created_at').split(" ").join("T") + "Z";
                return  new Date(new Date(created_at).toString()).getTimeFromNow();
            }),
            accessedTime: Ember.computed('last_accessed_at', function() {
                var last_accessed_at = this.get('token.last_accessed_at');
                console.log(last_accessed_at);
                if (last_accessed_at) {
                    var accessed_at = last_accessed_at.split(" ").join("T") + "Z";
                    return  new Date(new Date(accessed_at).toString()).getTimeFromNow();
                } else {
                    return 'Never';
                }
            }),

            //
            // Actions
            //
            actions: {
                revokeToken: function(id) {
                    Mist.tokensController.revokeToken(id);
                }
            }
        });
    }
)
