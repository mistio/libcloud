define('app/views/promo_list_item', [
    'text!app/templates/promo_list_item.html','ember'],
    /**
     *
     * Key page
     *
     * @returns Class
     */
    function(promo_list_item_html) {
        return Ember.View.extend({
            tagName: false,

            init: function() {
                this._super();
                // cannot have template in home.pt as pt complains
                this.set('template', Ember.Handlebars.compile(promo_list_item_html));
            },

            promoClick: function(){
                Mist.set('promo', this.promo);
            }
        });
    }
);
