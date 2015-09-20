define('app/views/confirmation', ['app/views/popup'],
    //
    //  Confirmation View
    //
    //  @returns Class
    //
    function (PopupComponent) {

        'use strict';

        return App.ConfirmationDialogComponent = PopupComponent.extend({

            layoutName: 'confirmation',
            controllerName: 'confirmationController',
            popupId: '#confirmation',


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
