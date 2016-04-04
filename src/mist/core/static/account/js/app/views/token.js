define('app/views/token', ['ember'],
    /**
     *  Token Item View
     *
     *  @returns Class
     */
    function() {

        'use strict';

        return App.TokenItemComponent = Ember.Component.extend({

            //
            //  Properties
            //
            layoutName: 'token',
            tagName: 'li',
            token: null,
            createdTime: Ember.computed('token.created_at', function() {
                var created_at = this.get('token.created_at').split(" ").join("T") + "Z";
                return new Date(new Date(created_at).toString()).getTimeFromNow();
            }),
            accessedTime: Ember.computed('last_accessed_at', function() {
                var last_accessed_at = this.get('token.last_accessed_at');
                if (last_accessed_at && last_accessed_at != 'Never') {
                    var accessed_at = last_accessed_at.split(" ").join("T") + "Z";
                    return new Date(new Date(accessed_at).toString()).getTimeFromNow();
                } else {
                    return 'Never';
                }
            }),
            isCollapsed: true,
            orgName: Ember.computed('token.org_id', function() {
                if (this.get('token.org_id')) {
                    return Mist.orgs
                        .filter(function(org) {
                            console.log(org, this.get('token.org_id'));
                            return org.id == this.get('token.org_id');
                        }, this)
                        .shift().name;
                }

                return null;
            }),

            //
            // Actions
            //
            actions: {
                toggleCollapse: function() {
                    if (this.get('isCollapsed')) {
                        this.set('isCollapsed', false);
                        Ember.run.next(this, function() {
                            this.$('.details').slideDown();
                        });
                    } else {
                        var that = this;
                        Ember.run.next(this, function() {
                            this.$('.details').slideUp(function() {
                                that.set('isCollapsed', true);
                            });
                        });
                    }
                },

                revokeToken: function(id) {
                    var token = Mist.tokensController.getToken(id);

                    Mist.dialogController.open({
                        type: DIALOG_TYPES.YES_NO,
                        head: 'Revoke token',
                        body: [{
                            paragraph: 'Are you sure you want to revoke this token: "' + token.name + '" ?'
                        }],
                        callback: function(didConfirm) {
                            if (didConfirm) {
                                Mist.tokensController.revokeToken(id);
                            }
                        }
                    });
                }
            }
        });
    }
)
