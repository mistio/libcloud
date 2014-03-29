define('app/views/user_actions', ['app/views/popup', 'ember'],
    //
    //  User Actions View
    //
    //  @returns Class
    //
    function (PopupView) {

        'use strict';

        return PopupView.extend({


            //
            //
            //  Methods
            //
            //


            open: function () {
                this._super();
                $('#extend-plan-bundle').hide();
                $('#select-promo-code').hide();
            },


            //
            //
            //  Actions
            //
            //


            actions: {

                backClicked: function () {
                    Mist.userActionsController.close();
                },


                grantAdminClicked: function () {
                    Mist.userActionsController.grantAdmin();
                },


                removeAdminClicked: function () {
                    Mist.userActionsController.revokeAdmin();
                },


                makePendingClicked: function () {
                    Mist.userActionsController.makePending();
                },


                makeConfirmedClicked: function () {
                    Mist.userActionsController.makeConfirmed();
                },


                assignPromoClicked: function () {
                    Mist.switchElementVisibility('select-promo-code');
                },


                extendPlanClicked: function () {
                    Mist.switchElementVisibility('extend-plan-bundle');
                },


                okClicked: function () {
                    Mist.switchElementVisibility('extend-plan-bundle');
                    Mist.userActionsController.extendPlan();
                },


                promoClicked: function (promo) {
                    Mist.switchElementVisibility('select-promo-code');
                    Mist.userActionsController.assignPromo(promo);
                }
            }
        });
    }
);
