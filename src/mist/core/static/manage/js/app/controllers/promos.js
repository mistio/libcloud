define('app/controllers/promos', [
    'app/models/promo_code',
    'ember'
    ],
    /**
     * Promo codes controller
     *
     * @returns Class
     */
    function(Promo) {
        return Ember.ArrayController.extend({
            content: [],
            promoCount: 0,

            getPromoCount: function(){
                this.set('promoCount', this.content.length);
            },


            init: function() {
                this._super();

                var that = this;

                Ember.run.next(function(){
                    $.getJSON('/promo_code', function(data) {
                        data.forEach(function(item){
                            console.log(item);
                            that.pushObject(Promo.create(item));
                        });
                    }).error(function() {
                        error(textstate, errorThrown, 'when getting promo codes');
                    });
                });
            }
        });
    }
);
