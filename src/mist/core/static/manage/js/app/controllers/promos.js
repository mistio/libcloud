define('app/controllers/promos', ['app/models/promo'],
    //
    //  Promos Controller
    //
    //  @returns Class
    //
    function (Promo) {

        'use strict';

        return Ember.Controller.extend(Ember.Evented, {

            //
            //  Properties
            //

            model: [],
            filteredPromos: [],
            searchTerm: null,
            loading: null,
            promoRequest: null,
            selectedPromos: [],
            creatingPromo: null,
            deletingPromo: null,


            //
            //  Initialization
            //

            load: function (callback) {
                var that = this;
                this.set('loading', true);
                Mist.ajax.GET('/promo_codes', {
                }).success(function (promos) {
                    that._setModel(promos);
                }).error(function () {
                    that._reload();
                    Mist.notificationController.notify('Failed to load promos');
                }).complete(function (success, promos) {
                    that.set('loading', false);
                    if (callback) callback(success, promos);
                });
            }.on('init'),


            //
            //  Methods
            //

            createPromo: function (promo, callback) {
                var expiration = new Date(
                    promo.expiration.year,
                    promo.expiration.month - 1,
                    promo.expiration.day
                ).getTime() / 1000;

                var that = this;
                this.set('creatingPromo', true);
                Mist.ajax.POST('/promo_codes', {
                    'title': promo.title,
                    'plans': promo.plans,
                    'expiration': expiration,
                    'discount': promo.discount,
                    'duration': promo.duration,
                    'max_users': promo.maxUsers,
                    'stripe_coupon': promo.useStripe,
                    'send_to_purchase': promo.sendToPurchase,
                }).success(function (promo) {
                    that._createPromo(promo);
                }).error(function (message) {
                    Mist.notificationController.notify(message);
                }).complete(function (success, promo) {
                    that.set('creatingPromo', false);
                    if (callback) callback(success, promo);
                });
            },

            deletePromo: function (promoTitle, callback) {
                var that = this;
                this.set('deletingPromo', true);
                Mist.ajax.DELETE('/promo_codes/' + promoTitle, {
                }).success(function () {
                    that._deletePromo(promoTitle);
                }).error(function () {
                    Mist.notificationController.notify('Failed to delete promo: ' + promoTitle);
                }).complete(function (success, promos) {
                    that.set('deletingPromo', false);
                    if (callback) callback(success, promos);
                });
            },

            getRequestedPromo: function () {
                return this.getPromo(this.promoRequest);
            },

            promoExists: function (promoTitle) {
                return !!this.getPromo(promoTitle);
            },

            getPromo: function (promoTitle) {
                return this.model.findBy('title', promoTitle);
            },


            //
            //  Pseudo-Private Methods
            //

            _reload: function () {
                Ember.run.later(this, function () {
                    this.load();
                }, 2000);
            },

            _setModel: function (promos) {
                Ember.run(this, function () {
                    var newModel = [];
                    promos.forEach(function (promo) {
                        newModel.push(Promo.create(promo));
                    });
                    this.set('model', newModel);
                    this.trigger('onPromoListChange');
                });
            },

            _createPromo: function (promo) {
                Ember.run(this, function () {
                    this.model.pushObject(Promo.create(promo));
                    this.trigger('onPromoListChange');
                });
            },

            _deletePromo: function (promoId) {
                Ember.run(this, function () {
                    this.model.removeObject(this.getPromo(promoId));
                    this.trigger('onPromoListChange');
                    this.trigger('onPromoDelete');
                });
            },

            _updateSelectedPromos: function () {
                Ember.run(this, function () {
                    var newSelectedPromos = [];
                    this.filteredPromos.forEach(function (promo) {
                        if (promo.selected) newSelectedPromos.push(promo);
                    });
                    this.set('selectedPromos', newSelectedPromos);
                    this.trigger('onSelectedPromosChange');
                });
            },

            _updateActivePromos: function () {
                var that = this;
                Ember.run(function () {
                    Mist.usersController.model.forEach(function(user) {
                        if (user.plan)
                            if (user.plan.promo_code)
                                if (that.promoExists(user.plan.promo_code))
                                    that.getPromo(user.plan.promo_code)
                                        .set('isActive', true);
                    });
                });
            },

            _updateFilteredPromos: function() {
                Ember.run(this, function() {
                    var promos = [];

                    if (this.searchTerm) {
                        var that = this;
                        this.model.forEach(function(promo) {
                            var regex = new RegExp(that.searchTerm, 'i');

                            if (regex.test(promo.title)) {
                                promos.push(promo);
                            } else {
                                if (promo.selected) {
                                    promo.set('selected', false);
                                }
                            }
                        });
                    } else {
                        promos = this.model;
                    }

                    this.set('filteredPromos', promos);
                });
            },

            _clearSearch: function() {
                this.set('searchTerm', null);
            },


            //
            //  Observers
            //

            selectedPromosObserver: function () {
                Ember.run.once(this, '_updateSelectedPromos');
            }.observes('model.@each.selected'),

            activePromoObserver: function () {
                Ember.run.once(this, '_updateActivePromos');
            }.observes('model.[]', 'Mist.usersController.model'),

            filteredPromosObserver: function() {
                Ember.run.once(this, '_updateFilteredPromos');
            }.observes('searchTerm', 'model.[]')
        });
    }
);
