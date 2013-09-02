define('app/views/invitation_dialog', [
    'text!app/templates/invitation_dialog.html',
    'ember'
    ],
    /**
     *
     * Machine page
     *
     * @returns Class
     */
    function(invitation_dialog_html) {
        return Ember.View.extend({
            tagName: false,

            invite: function() {
                Mist.usersController.inviteUsers($('#invitation-emails').val());
            },

            init: function() {
                this._super();
                // cannot have template in home.pt as pt complains
                this.set('template', Ember.Handlebars.compile(invitation_dialog_html));
            },
        });
    }
);
