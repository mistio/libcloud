define('app/views/promo_create', ['app/views/panel', 'ember'],
    //
    //  Promo Create View
    //
    //  @returns Class
    //
    function (PanelView) {

        'use strict';

        return PanelView.extend({


            //
            //
            //  Methods
            //
            //


            refreshCheckboxes: function () {
                Ember.run.next(this, function () {
                    $(this.panelId + ' .ember-checkbox')
                        .checkboxradio('refresh');
                });
            },


            //
            //
            //  Actions
            //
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
