define('app/views/promo_list_item', ['app/views/list_item', 'text!app/templates/promo_list_item.html', 'ember'],
    /**
     *  Promo List Item View
     *
     *  @returns Class
     */
    function(ListItemView, promo_list_item_html) {
        return ListItemView.extend({

            /**
             *  Properties
             */

            promo: null,
            template: Ember.Handlebars.compile(promo_list_item_html),


            /**
             *
             *  Methods
             *
             */

            updateCheckbox: function () {
                var element = $('#' + this.elementId + ' input.ember-checkbox');
                Ember.run.next(this, function () {
                    if (element.checkboxradio) {
                        element.checkboxradio()
                               .checkboxradio('refresh');
                    }
                });
            },


            /**
             *
             *  Observers
             *
             */

            promoSelectedObserver: function () {
                Ember.run.once(this, 'updateCheckbox');
            }.observes('promo.selected')
        });
    }
);
