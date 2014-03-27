define('app/views/confirmation', ['app/views/popup'],
    //
    //  Confirmation View
    //
    //  @returns Class
    //
    function (PopupView) {

        'use strict';

        return PopupView.extend({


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
