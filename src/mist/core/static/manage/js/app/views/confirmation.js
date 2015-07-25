define('app/views/confirmation', ['app/views/popup'],
    //
    //  Confirmation View
    //
    //  @returns Class
    //
    function (PopupView) {

        'use strict';

        return App.ConfirmationView = PopupView.extend({

            templateName: 'confirmation',
            controllerName: 'confirmationController',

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
