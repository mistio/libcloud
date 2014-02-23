define('app/controllers/promos', ['app/models/promo', 'ember'],
    /**
     *  Promos Controller
     *
     *  @returns Class
     */
    function(Promo) {
        return Ember.ArrayController.extend(Ember.Evented, {

            /**
             *  Properties
             */

            content: [],
            loading: null,
            promoRequest: null,
            selectedPromos: [],

            /**
             *
             *  Initialization
             *
             */

            load: function(callback) {
                var that = this;
                this.set('loading', true);
                Mist.ajax.GET('/promo_codes', {
                }).success(function(promos) {
                    that._setContent(promos);
                }).error(function() {
                    that._reload();
                    Mist.notificationController.notify('Failed to load promos');
                }).complete(function(success, promos) {
                    that.set('loading', false);
                    if (callback) callback(success, promos);
                });
            }.on('init'),


            /**
             *
             *  Methods
             *
             */

             deletePromo: function(promoTitle, callback) {
                var that = this;
                this.set('deletingPromo', true);
                Mist.ajax.DELETE('/promo_codes/' + promoTitle, {
                }).success(function() {
                    that._deletePromo(promoTitle);
                }).error(function() {
                    Mist.notificationController.notify('Failed to delete promo: ' + promoTitle);
                }).complete(function(success, promos) {
                    that.set('deletingPromo', false);
                    if (callback) callback(success, promos);
                });
             },


            getRequestedPromo: function() {
                if (this.promoRequest) {
                    return this.getPromo(this.promoRequest);
                }
            },


             getPromo: function(promoTitle) {
                return this.content.findBy('title', promoTitle);
             },


            /**
             *
             *  Pseudo-Private Methods
             *
             */

            _reload: function() {
                Ember.run.later(this, function() {
                    this.load();
                }, 2000);
            },


            _setContent: function(promos) {
                Ember.run(this, function() {
                    var newContent = [];
                    promos.forEach(function(promo) {
                        promo.id = promo.title;
                        newContent.push(Promo.create(promo));
                    });
                    this.set('content', newContent);
                    this.trigger('onPromoListChange');
                });
            },


            _deletePromo: function(promoId) {
                Ember.run(this, function() {
                    this.content.removeObject(this.getPromo(promoId));
                    this.trigger('onPromoListChange');
                    this.trigger('onPromoDelete');
                });
            },


            _updateSelectedPromos: function() {
                Ember.run(this, function() {
                    var newSelectedPromos = [];
                    this.content.forEach(function(promo) {
                        if (promo.selected) newSelectedPromos.push(promo);
                    });
                    this.set('selectedPromos', newSelectedPromos);
                    this.trigger('onSelectedPromosChange');
                });
            },


            /**
             * 
             *  Observers
             * 
             */

            selectedPromosObserver: function() {
                Ember.run.once(this, '_updateSelectedPromos');
            }.observes('content.@each.selected')
        });
    }
);
