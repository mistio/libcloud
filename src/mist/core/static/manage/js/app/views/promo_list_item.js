define('app/views/promo_list_item', ['app/views/list_item'],
    //
    //  Promo List Item View
    //
    //  @returns Class
    //
    function (ListItemComponent) {

        'use strict';

        return App.PromoListItemComponent = ListItemComponent.extend({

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
