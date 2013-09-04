define('app/views/promo', [
    'text!app/templates/promo.html','ember'],
    /**
     *
     * Key page
     *
     * @returns Class
     */
    function(promo_html) {
        return Ember.View.extend({
            tagName: false,

            init: function() {
                this._super();
                // cannot have template in home.pt as pt complains
                this.set('template', Ember.Handlebars.compile(promo_html));
            },
        });
    }
);
