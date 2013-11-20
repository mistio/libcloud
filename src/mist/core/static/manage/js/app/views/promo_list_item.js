define('app/views/promo_list_item', [
    'text!app/templates/promo_list_item.html',
    'ember'],
    /**
     * Promo List Item View
     *
     * @returns Class
     */
    function(promo_list_item_html) {
        return Ember.View.extend({

            tagName: false,
            template: Ember.Handlebars.compile(promo_list_item_html),

            promoClick: function(){
                Mist.set('promo', this.promo);
            }
        });
    }
);
