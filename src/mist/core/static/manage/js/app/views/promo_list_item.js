define('app/views/promo_list_item', ['app/views/list_item'],
    //
    //  Promo List Item View
    //
    //  @returns Class
    //
    function (ListItemView) {

        'use strict';

        return ListItemView.extend({


            //
            //
            //  Properties
            //
            //


            promo: null,


            //
            //
            //  Methods
            //
            //


            updateCheckbox: function () {
                Ember.run.next(this, function () {
                    $('#' + this.elementId + ' input').checkboxradio('refresh');
                });
            },


            //
            //
            //  Observers
            //
            //


            promoSelectedObserver: function () {
                Ember.run.once(this, 'updateCheckbox');
            }.observes('promo.selected')
        });
    }
);
