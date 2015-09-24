define('app/views/promo_create', ['app/views/panel'],
    //
    //  Promo Create View
    //
    //  @returns Class
    //
    function (PanelComponent) {

        'use strict';

        return App.PromoCreateComponent = PanelComponent.extend({

            layoutName: 'promo_create',
            controllerName: 'promoCreateController',
            panelId: '#promo-create',


            //
            //  Methods
            //

            refreshCheckboxes: function () {
                Ember.run.next(this, function () {
                    $(this.panelId + ' .ember-checkbox')
                        .checkboxradio('refresh');
                });
            },


            //
            //  Actions
            //

            actions: {
                backClicked: function () {
                    Mist.promoCreateController.close();
                },

                createClicked: function () {
                    Mist.promoCreateController.create();
                }
            }
        });
    }
);
