define('app/views/promo_list', ['app/views/page', 'text!app/templates/promo_list.html', 'ember'],
    /**
     * Promo List View
     *
     * @returns Class
     */
    function(PageView, promo_list_html) {
        return PageView.extend({

            template: Ember.Handlebars.compile(promo_list_html),

            load: function() {
                info('promo_list');
            }.on('didInsertElement'),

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
