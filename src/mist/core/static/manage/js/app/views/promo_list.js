define('app/views/promo_list', ['app/views/page', 'text!app/templates/promo_list.html', 'ember'],
    /**
     *  Promo List View
     *
     *  @returns Class
     */
    function(PageView, promo_list_html) {
        return PageView.extend({

            /**
             *  Properties
             */

            template: Ember.Handlebars.compile(promo_list_html),



            /**
             *
             *  Initialization
             *
             */

            load: function () {

                // Add event listeners
                Mist.promosController.on('onSelectedPromosChange', this, 'updateFooter');

                this.updateFooter();

            }.on('didInsertElement'),


            unload: function () {

                // Remove event listeners
                Mist.promosController.off('onSelectedPromosChange', this, 'updateFooter');

            }.on('willDestroyElement'),


            /**
             *
             *  Methods
             *
             */

            updateFooter: function () {
                switch (Mist.promosController.selectedPromos.length) {
                case 0:
                    $('#promo-list-page .ui-footer').slideUp();
                    break;
                case 1:
                    $('#promo-list-page .ui-footer').slideDown().find('a').removeClass('ui-state-disabled');
                    break;
                default:
                    $('#promo-list-page .ui-footer').slideDown().find('a').addClass('ui-state-disabled');
                    break;
                }
            },


            /**
             *
             *  Actions
             *
             */

            actions: {


                selectClicked: function() {
                    $('#select-promos-popup').popup('open');
                },


                selectionModeClicked: function(mode) {

                    $('#select-promos-popup').popup('close');

                    Ember.run(function () {
                        Mist.promosController.content.forEach(function (promo) {
                            promo.set('selected', mode);
                        });
                    });
                },


                deleteClicked: function() {
                    Mist.notificationController.timeNotify("Yeaaah... we don't do that, sorry! Ask dr to implement " +
                                                           "a delete function for promo codes", 4000);
                },


                createClicked: function() {
                    Mist.promoCreateController.open();
                }
            }
        });
    }
);
