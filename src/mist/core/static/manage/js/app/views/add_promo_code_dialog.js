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
