define('app/views/promo', [
    'text!app/templates/promo.html',
    'ember'],
    /**
     * Single Promo View
     *
     * @returns Class
     */
    function(promo_html) {
        return Ember.View.extend({

            tagName: false,
            template: Ember.Handlebars.compile(promo_html)
        });
    }
);
