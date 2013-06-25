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

            invite: function() {
                Mist.usersController.inviteUsers($('#invitation-emails').val());
            },

            template: Ember.Handlebars.compile(invitation_dialog_html)
        });
    }
);
