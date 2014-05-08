define('app/views/promo_list_item', ['app/views/templated'],
    //
    //  Promo List Item View
    //
    //  @returns Class
    //
    function (TemplatedView) {

        'use strict';

        return TemplatedView.extend({


            //
            //
            //  Properties
            //
            //


            promo: null,
            tagName: 'li',


            //
            //
            //  Methods
            //
            //


            updateCheckbox: function () {
                $('#' + this.elementId + ' label')
                    .removeClass(this.promo.selected ? 'ui-checkbox-off' : 'ui-checkbox-on')
                    .addClass(this.promo.selected ? 'ui-checkbox-on' : 'ui-checkbox-off');
            },


            //
            //
            //  Actions
            //
            //


            actions: {

                checkboxClicked: function () {
                    this.promo.set('selected', !this.promo.selected);
                },


                linkClicked: function () {
                    Mist.Router.router.transitionTo('promo', this.promo);
                }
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
