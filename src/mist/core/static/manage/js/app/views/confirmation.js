define('app/views/confirmation', ['text!app/templates/confirmation.html', 'ember'],
    /**
     *
     * Confirmation View
     *
     * @returns Class
     */
    function(confirmation_html) {
        return Ember.View.extend({

            template: Ember.Handlebars.compile(confirmation_html),

            attributeBindings: ['data-role',],

            actions: {
                yesClicked: function() {
                    Mist.confirmationController.confirm();
                },
                
                noClicked: function() {
                   $('#confirmation-popup').popup('close');
                }
            }
        });
    }
);
