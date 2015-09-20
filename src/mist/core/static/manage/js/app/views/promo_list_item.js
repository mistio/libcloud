define('app/views/promo_list_item', [],
    //
    //  Promo List Item View
    //
    //  @returns Class
    //
    function () {

        'use strict';

        return App.PromoListItemComponent = Ember.Component.extend({

            //
            //  Properties
            //
            //

            promo: null,
            tagName: 'li',
            layoutName: 'promo_list_item',


            //
            //  Methods
            //

            updateCheckbox: function () {
                $('#' + this.elementId + ' label')
                    .removeClass(this.promo.selected ? 'ui-checkbox-off' : 'ui-checkbox-on')
                    .addClass(this.promo.selected ? 'ui-checkbox-on' : 'ui-checkbox-off');
            },


            //
            //  Actions
            //


            actions: {
                checkboxClicked: function () {
                    this.promo.set('selected', !this.promo.selected);
                }
            },


            //
            //  Observers
            //

            promoSelectedObserver: function () {
                Ember.run.once(this, 'updateCheckbox');
            }.observes('promo.selected')
        });
    }
);
