define('app/views/confirmation', ['text!app/templates/confirmation.html', 'ember'],
    //
    //  Confirmation View
    //
    //  @returns Class
    //
    function (confirmation_html) {

        'use strict';

        return Ember.View.extend({


            //
            //
            //  Properties
            //
            //


            template: Ember.Handlebars.compile(confirmation_html),


            //
            //
            //  Actions
            //
            //


            actions: {

                confirm: function (didConfirm) {
                    Mist.confirmationController.confirm(didConfirm);
                }
            }
        });
    }
);
