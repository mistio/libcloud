define('app/views/add_promo_code_dialog', [
    'app/models/promo',
    'text!app/templates/add_promo_code_dialog.html',
    'ember'
    ],
    /**
     * Add promo code dialog
     *
     * @returns Class
     */
    function(Promo, add_promo_code_dialog_html) {
        return Ember.View.extend({

            tagName: false,
            template: Ember.Handlebars.compile(add_promo_code_dialog_html),

            planClicked: function(event) {
                var plan = event.target.title;
                Mist.promoAddController.set('newPromoPlan', plan);
                $('#select-plan-colapsible').trigger('collapse');
                $('#select-plan-colapsible span.ui-btn-text').text(plan);
            },

            useStripeToggled: function(useStripe) {
                if (Mist.promoAddController.newPromoUseStripe && (Mist.promoAddController.newPromoDiscount != 100)) {
                    Ember.run.next(function() {
                        alert('How the heck are you gonna charge dat fellow without stripe??');
                        $('#stripe-toggle').val('Yes').slider('refresh').trigger('slidestop');
                    });
                    return;
                }
                Mist.promoAddController.set('newPromoUseStripe', !Mist.promoAddController.newPromoUseStripe);
            },

            discountObserver: function() {
                if ((!Mist.promoAddController.newPromoUseStripe) && (Mist.promoAddController.newPromoDiscount != 100)) {
                    Mist.promoAddController.set('newPromoUseStripe', true);
                    $('#stripe-toggle').val('Yes').slider('refresh');
                }
            }.observes('Mist.promoAddController.newPromoDiscount'),

            backClicked: function() {
                $('#dialog-add-promo').popup('close');
                $('#dialog-add-promo').hide();
            },

            addClicked: function() {
                if (Mist.promoAddController.newPromoReady) {
                    Mist.promoAddController.addPromo();
                } else {
                    alert('Fill all fields');
                }
            }
        });
    }
);
