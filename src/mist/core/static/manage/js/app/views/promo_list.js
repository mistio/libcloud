define('app/views/promo_list', ['app/views/page', 'text!app/templates/promo_list.html'],
    //
    //  Promo List View
    //
    //  @returns Class
    //
    function (PageView, promo_list_html) {

        'use strict';

        return PageView.extend({


            //
            //
            //  Properties
            //
            //


            template: Ember.Handlebars.compile(promo_list_html),


            //
            //
            //  Initialization
            //
            //


            load: function () {

                // Add event listeners
                Mist.promosController.on('onSelectedPromosChange', this, 'updateFooter');

                this.updateFooter();

            }.on('didInsertElement'),


            unload: function () {

                // Remove event listeners
                Mist.promosController.off('onSelectedPromosChange', this, 'updateFooter');

            }.on('willDestroyElement'),


            //
            //
            //  Methods
            //
            //


            updateFooter: function () {
                if (Mist.promosController.selectedPromos.length)
                    $('#promo-list-page .ui-footer').slideDown();
                else
                    $('#promo-list-page .ui-footer').slideUp();
            },


            //
            //
            //  Actions
            //
            //


            actions: {


                selectClicked: function () {
                    $('#select-promos-popup').popup('open');
                },


                selectionModeClicked: function (mode) {

                    $('#select-promos-popup').popup('close');

                    Ember.run(function () {
                        Mist.promosController.content.forEach(function (promo) {
                            promo.set('selected', mode);
                        });
                    });
                },


                deleteClicked: function () {

                    var promoTitles = Mist.arrayToListString(Mist.promosController.selectedPromos, 'id');
                    var text = 'Are you sure you want to delete these promos: ' + promoTitles + ' ?';

                    Mist.confirmationController.open(text, 'Delete promos', function (didConfirm) {
                        if (didConfirm)
                            Mist.promosController.selectedPromos.forEach(function (promo) {
                                Mist.promosController.deletePromo(promo.title);
                            });
                    });
                },


                createClicked: function () {
                    Mist.promoCreateController.open();
                }
            }
        });
    }
);
