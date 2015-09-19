define('app/views/confirmation', ['app/views/popup'],
    //
    //  Confirmation View
    //
    //  @returns Class
    //
    function (PopupComponent) {

        'use strict';

        return App.ConfirmationComponent = PopupComponent.extend({

            layoutName: 'confirmation',
            controllerName: 'confirmationController',

            //
            //  Actions
            //

            actions: {
                confirm: function (didConfirm) {
                    Mist.confirmationController.confirm(didConfirm);
                }
            }
        });
    }
);
