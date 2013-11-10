define('app/views/promos', [
    'text!app/templates/promos.html',
    'ember'],
    /**
     * Promo List View
     *
     * @returns Class
     */
    function(promos_html) {
        return Ember.View.extend({

            tagName: false,
            template: Ember.Handlebars.compile(promos_html),

            openPromoDialog: function(){
                $.mobile.changePage('#dialog-add-promo');
            },
        });
    }
);
