define('app/views/promo_list', [
    'text!app/templates/promo_list.html',
    'ember'],
    /**
     * Promo List View
     *
     * @returns Class
     */
    function(promo_list_html) {
        return Ember.View.extend({

            tagName: false,
            template: Ember.Handlebars.compile(promo_list_html),

            openPromoDialog: function(){
                Mist.promoAddController.clear();
                $('#dialog-add-promo').show();
                $('#dialog-add-promo').popup('open');
                Ember.run.next(function() {
                    $("input[type='checkbox']").checkboxradio();
                    $("input[type='checkbox']").checkboxradio('refresh');
                });
            },
        });
    }
);
