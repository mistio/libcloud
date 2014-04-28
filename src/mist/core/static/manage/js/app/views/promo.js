define('app/views/promo', ['app/views/page'],
    //
    //  Promo View
    //
    //  @returns Class
    //
    function (PageView) {

        'use strict';

        return PageView.extend({


            //
            //
            //  Properties
            //
            //


            promo: null,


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
                    var text = 'Are you sure you want to delete "' + promoTitle + '" ?';

                    Mist.confirmationController.open(text, 'Delete promo', function (didConfirm) {
                        if (didConfirm)
                            Mist.promosController.deletePromo(promoTitle, function (success) {
                                if (success)
                                    Mist.Router.router.transitionTo('promos');
                            });
                    });
                },


                userClicked: function (user) {

                    // Why on earth does is user
                    // recieved as a char array?
                    // Needs inspection
                    user = user.concat();

                    Mist.Router.router.transitionTo('user',
                        Mist.usersController.getUser(user));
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
