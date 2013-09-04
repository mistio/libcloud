define('app/views/promos', [
    'text!app/templates/promos.html', 'ember'],
    /**
     *
     * Promos page
     *
     * @returns Class
     */
    function(promos_html) {
        return Ember.View.extend({
            tagName: false,

            init: function() {
                this._super();
                // cannot have template in home.pt as pt complains
                this.set('template', Ember.Handlebars.compile(promos_html));
            },

            openPromoDialog: function(){
                $.mobile.changePage('#dialog-add-promo');
            },
        });
    }
);
