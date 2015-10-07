define('app/views/promo_list', ['app/views/page'],
    //
    //  Promo List View
    //
    //  @returns Class
    //
    function (PageView) {

        'use strict';

        return App.PromoListView = PageView.extend({

            templateName: 'promo_list',

            //
            //
            //  Initialization
            //
            //


            load: function () {

                // Add event listeners
                Mist.promosController.on('onSelectedPromosChange', this, 'updateFooter');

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
                    $('#select-promos').popup('open');
                },


                selectionModeClicked: function (mode) {

                    $('#select-promos').popup('close');

                    Ember.run(function () {
                        Mist.promosController.model.forEach(function (promo) {
                            promo.set('selected', mode);
                        });
                    });
                },


                deleteClicked: function () {

                    var promoTitles = Mist.arrayToListString(Mist.promosController.selectedPromos, 'id');
                    var text = 'Are you sure you want to delete ' + (Mist.promosController.selectedPromos.length > 1 ? 'these promos: ' : 'this promo: ') + promoTitles + ' ?';

                    Mist.confirmationController.open(text, 'Delete promos', function (didConfirm) {
                        if (didConfirm)
                            Mist.promosController.selectedPromos.forEach(function (promo) {
                                Mist.promosController.deletePromo(promo.title);
                            });
                    });
                },


                createClicked: function () {
                    Mist.promoCreateController.open();
                },


                clearClicked: function () {
                    Mist.promosController._clearSearch();
                }
            }
        });
    }
);
