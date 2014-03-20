define('app/views/confirmation', ['app/views/popup', 'text!app/templates/confirmation.html', 'ember'],
    //
    //  Confirmation View
    //
    //  @returns Class
    //
    function (PopupView, confirmation_html) {

        'use strict';

        return PopupView.extend({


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
