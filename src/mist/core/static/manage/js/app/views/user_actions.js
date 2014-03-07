define('app/views/user_actions', ['app/views/page', 'text!app/templates/user_actions.html', 'ember'],
    /**
     *  User Actions View
     *
     *  @returns Class
     */
    function(PageView, user_actions_html) {
        return PageView.extend({

            template: Ember.Handlebars.compile(user_actions_html),

            extendCurrentPlan: function() {
                $('#extend-plan-bundle').slideDown();
            },

            extendCurrentPlanOk: function() {
                var days = $('#extend-plan-bundle input').val();
                var users = this.getSelectedUsers();
                users.forEach(function(user) {
                    $.ajax({
                        url: '/users/' + user.email,
                        type: 'POST',
                        data: JSON.stringify({
                            'action': 'extend_plan',
                            'days': days,
                        }),
                        success: function(data) {
                            $('#extend-plan-bundle').slideUp();
                        },
                        error: function(jqXHR) {
                            alert(jqXHR.responseText);
                        }
                    });
                });
            },

            openPromoCode: function() {
                $('#input-promo-container').show();
            },

            assignPromoCode: function() {
                var users = this.getSelectedUsers();
                users.forEach(function(user) {
                    user.assign_promo_code($('.promo-collapsible h2 .ui-btn-text').text());
                });
            },

            selectPromo: function(promo) {
                info(promo);
                $('.promo-collapsible span.ui-btn-text').text(promo.context);
                $('.promo-collapsible').trigger('collapse');
                return false;
            },


            actions: {


                backClicked: function() {
                    Mist.userActionsController.close();
                },

                grantAdminClicked: function() {
                    Mist.userActionsController.grandAdmin();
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

                promoClicked: function(promo) {
                    $('#select-promo-code').slideUp();
                    Mist.userActionsController.assignPromo(promo);
                },

                assignPromoClicked: function() {
                    var promoList = $('#select-promo-code')
                    if (promoList.css('display') == 'none') {
                        promoList.slideDown();
                    } else {
                        promoList.slideUp();
                    }
                },
            }
        });
    }
);
