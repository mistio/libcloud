define('app/views/confirmation_dialog', ['text!app/templates/confirmation_dialog.html', 'ember'],
    /**
     *
     * Confirmation Dialog
     *
     * @returns Class
     */
    function(confirmation_dialog_html) {
        return Ember.View.extend({

            confirm: function(){
                Mist.confirmationController.confirm();
            },

            template: Ember.Handlebars.compile(confirmation_dialog_html)
        });
    }
);
