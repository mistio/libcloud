define('app/views/user_actions', ['app/views/page', 'text!app/templates/user_actions.html', 'ember'],
    /**
     *  User Actions View
     *
     *  @returns Class
     */
    function(PageView, user_actions_html) {
        return PageView.extend({

            template: Ember.Handlebars.compile(user_actions_html),

            actions: {


                backClicked: function() {
                    Mist.userActionsController.close();
                },

                grantAdminClicked: function() {
                    Mist.userActionsController.grantAdmin();
                },

                removeAdminClicked: function() {
                    Mist.userActionsController.revokeAdmin();
                },

                makePendingClicked: function() {
                    Mist.userActionsController.makePending();
                },

                makeConfirmedClicked: function() {
                    Mist.userActionsController.makeConfirmed();
                },

                assignPromoClicked: function() {
                    Mist.switchElementVisibility('select-promo-code');
                },

                extendPlanClicked: function() {
                    Mist.switchElementVisibility('extend-plan-bundle');
                },

                okClicked: function() {
                    Mist.switchElementVisibility('extend-plan-bundle');
                    Mist.userActionsController.extendPlan();
                },

                promoClicked: function(promo) {
                    Mist.switchElementVisibility('select-promo-code');
                    Mist.userActionsController.assignPromo(promo);
                }
            }
        });
    }
);
