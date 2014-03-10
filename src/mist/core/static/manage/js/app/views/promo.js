define('app/views/promo', ['app/views/page', 'text!app/templates/promo.html'],
    //
    //  Promo View
    //
    //  @returns Class
    //
    function (PageView, promo_html) {

        'use strict';

        return PageView.extend({


            //
            //
            //  Properties
            //
            //


            promo: null,
            template: Ember.Handlebars.compile(promo_html),


            //
            //
            //  Initialization
            //
            //


            load: function () {

                // Add event listeners
                Mist.promosController.on('onPromoListChange', this, 'updateModel');

                this.updateModel();

            }.on('didInsertElement'),


            unload: function () {

                // Remove event listeners
                Mist.promosController.off('onPromoListChange', this, 'updateModel');

            }.on('willDestroyElement'),


            //
            //
            //  Methods
            //
            //


            updateModel: function () {

                // Check if user has requested a specific promo
                // through the address bar and retrieve it
                var promo = Mist.promosController.getRequestedPromo();
                if (promo)
                    this.get('controller').set('model', promo);

                // Get a reference of promo model
                this.set('promo', this.get('controller').get('model'));

                // Render users
                Ember.run.next(function () {
                    $('#promo-users').parent().trigger('create');
                })
            },


            //
            //
            //  Actions
            //
            //


            actions: {


                deleteClicked: function () {

                    var promoTitle = this.promo.title;

                    Mist.confirmationController.set('title', 'Delete promo');
                    Mist.confirmationController.set('text', 'Are you sure you want to delete "' +
                        promoTitle + '" ?');
                    Mist.confirmationController.set('callback', function () {
                        Mist.promosController.deletePromo(promoTitle, function (success) {

                            // Wait for the confirmation popup to close
                            // before navigating to #/promos. Else, the
                            // rest of the popups will never open
                            Ember.run.later(function () {
                                if (success)
                                    Mist.Router.router.transitionTo('promos');
                            }, 300);

                        });
                    });
                    Mist.confirmationController.show();
                }
            },


            //
            //
            //  Observers
            //
            //


            modelObserver: function () {
                Ember.run.once(this, 'updateModel');
            }.observes('controller.model'),
        });
    }
);
