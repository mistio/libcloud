define('app/views/promo_create', ['app/models/promo', 'app/views/panel', 'ember'],
    //
    //  Promo Create View
    //
    //  @returns Class
    //
    function (Promo, PanelView) {

        'use strict';

        return PanelView.extend({


            //
            //
            //  Actions
            //
            //


            actions: {

                planClicked: function (event) {
                    var plan = event.target.title;
                    Mist.promoCreateController.set('newPromoPlan', plan);
                    $('#select-plan-colapsible').trigger('collapse');
                    $('#select-plan-colapsible span.ui-btn-text').text(plan);
                },


                useStripeToggled: function (useStripe) {
                    Mist.promoCreateController.set('newPromoUseStripe', !Mist.promoCreateController.newPromoUseStripe);
                },


                discountObserver: function () {
                    if ((!Mist.promoCreateController.newPromoUseStripe) &&
                        (Mist.promoCreateController.newPromoDiscount != 100)) {
                        Mist.promoCreateController.set('newPromoUseStripe', true);
                        $('#stripe-toggle').val('Yes').slider('refresh');
                    }
                }.observes('Mist.promoCreateController.newPromoDiscount'),


                backClicked: function () {
                    Mist.promoCreateController.close();
                },


                createClicked: function () {
                    if (Mist.promoCreateController.newPromoReady)
                        Mist.promoCreateController.create();
                    else
                        Mist.notificationController.notify('Fill all fields');
                }
            }
        });
    }
);
