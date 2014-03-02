define('app/controllers/examples', ['app/controllers/content', 'app/models/promo', 'ember'],
    /**
     *  Examples Controller
     *
     *  @returns Class
     */
    function(ContentController, Promo) {
        return ContentController.extend({

            name: 'promo_codes',

            hi: function(callback) {
                this.set('model', Promo);
                this.load();
            }.on('init')
        });
    }
);
