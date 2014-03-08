define('app/views/promo_list_item', ['app/views/list_item', 'text!app/templates/promo_list_item.html', 'ember'],
    //
    //  Promo List Item View
    //
    //  @returns Class
    //
    function (ListItemView, promo_list_item_html) {

        'use strict';

        return ListItemView.extend({


            //
            //
            //  Properties
            //
            //


            promo: null,
            template: Ember.Handlebars.compile(promo_list_item_html),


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
