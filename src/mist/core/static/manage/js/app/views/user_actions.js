define('app/views/user_actions', ['app/views/popup'],
    //
    //  User Actions View
    //
    //  @returns Class
    //
    function (PopupComponent) {

        'use strict';

        return App.UserActionsComponent = PopupComponent.extend({

            layoutName: 'user_actions',
            controllerName: "userActionsController",
            popupId: "#user-actions",

            //
            //  Methods
            //
            open: function () {
                this._super();
                $('#extend-plan-bundle').hide();
                $('#select-promo-code').hide();
            },

            //
            //  Actions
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

                // Promo assignment
                assignPromoClicked: function () {
                    Mist.switchElementVisibility('select-promo-code');
                },

                promoClicked: function (promo) {
                    Mist.switchElementVisibility('select-promo-code');
                    Mist.userActionsController.assignPromo(promo);
                },

                // Enterprise assignment
                assignEnterpriseClicked: function () {
                    Mist.switchElementVisibility('enterprise-plan-bundle');
                },

                assignEnterpriseOkClicked: function () {
                    Mist.switchElementVisibility('enterprise-plan-bundle');
                    Mist.userActionsController.assignEnterprise();
                },

                removeEnterpriseClicked: function () {
                    Mist.userActionsController.removeEnterprise();
                },

                // Plan extention
                extendPlanClicked: function () {
                    Mist.switchElementVisibility('extend-plan-bundle');
                },

                extendPlanOkClicked: function () {
                    Mist.switchElementVisibility('extend-plan-bundle');
                    Mist.userActionsController.extendPlan();
                }
            }
        });
    }
);
