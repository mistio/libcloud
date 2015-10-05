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

            discountOptions: Ember.computed(function() {
                return this.range(100, 1);
            }),

            expirationDayOptions: Ember.computed('Mist.promoCreateController.newPromo.expiration.month', function() {
                var bigMonths = [1,3,5,7,8,10,12];
                return Mist.promoCreateController.newPromo && bigMonths.indexOf(Mist.promoCreateController.newPromo.expiration.month) != -1 ? this.range(31, 1) : this.range(30, 1);
            }),

            expirationMonthOptions: Ember.computed(function() {
                return this.range(12, 1);
            }),

            expirationYearOptions: Ember.computed(function() {
                var year = (new Date()).getFullYear(),
                futureYear = year + 15;
                return this.range(futureYear, year);
            }),


            //
            //  Methods
            //

            clear: function() {
                Ember.run.next(this, function () {
                    this.refreshCheckboxes();
                    $('select').each(function() {
                        $(this)
                        .find('option:eq(0)').attr('selected', 'selected').end()
                        .selectmenu("refresh", true);
                    });
                });
            },

            refreshCheckboxes: function () {
                $(this.panelId + ' .ember-checkbox').checkboxradio('refresh');
            },

            selectedValue: function(el, values) {
                var selectedIndex = el.selectedIndex - 1;
                return selectedIndex > -1 ? values[selectedIndex] : null;
            },

            range: function(end, start, step) {
                var start = start || 0,
                step = step || 1, result = [], item = start;

                while(item <= end) {        
                    result.push(item);
                    item += step;
                }

                return result;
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
                },

                changePromoDiscount: function() {
                    var discount = this.selectedValue(this.$('select#promo-discount')[0], this.get('discountOptions'));
                    Mist.promoCreateController.changePromoDiscount(discount);
                },

                changePromoExpirationYear: function() {
                    var year = this.selectedValue(this.$('select#promo-expiration-year')[0], this.get('expirationYearOptions'));
                    Mist.promoCreateController.changePromoExpirationYear(year);
                },

                changePromoExpirationMonth: function() {
                    var month = this.selectedValue(this.$('select#promo-expiration-month')[0], this.get('expirationMonthOptions'));
                    Mist.promoCreateController.changePromoExpirationMonth(month);
                },

                changePromoExpirationDay: function() {
                    var day = this.selectedValue(this.$('select#promo-expiration-day')[0], this.get('expirationDayOptions'));
                    Mist.promoCreateController.changePromoExpirationDay(day);
                }
            }
        });
}
);
