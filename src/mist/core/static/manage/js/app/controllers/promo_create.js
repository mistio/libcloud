define('app/controllers/promo_create', ['app/models/promo', 'ember'],
    //
    //  Promo Create Controller
    //
    //  @returns Class
    //
    function (Promo) {

        'use strict';

        return Ember.Object.extend({


            //
            //
            //  Properties
            //
            //


            newPromoReady: null,
            newPromoPlan: null,
            newPromoTitle: null,
            newPromoMaxUsers: null,
            newPromoDiscount: null,
            newPromoDuration: null,
            newPromoUseStripe: null,
            newPromoExpiration: null,
            newPromoSendToPurchase: null,

            newPromoDay: null,
            newPromoMonth: null,
            newPromoYear: null,
            newPromoHasBasic: false,
            newPromoHasStartup: false,
            newPromoHasEnterprise: false,

            timeFromNow: null,
            creatingPromo: null,


            //
            //
            //  Methods
            //
            //


            open: function () {
                // In case page is scrolled, opening the
                // panel introduces an unpleasant view.
                // Scrolling to top fixes that
                $('.ui-page-active').animate({
                    scrollTop: 0
                }, 'slow');
                $('#create-promo-panel .ui-panel-inner').animate({
                    scrollTop: 0
                }, 'slow');
                $('#create-promo-panel').panel('open');
                $('.ui-panel-dismiss-position-right').css('right', ($(
                    '.ui-panel-position-right.ui-panel-open').width()));
                Ember.run.next(function () {
                    var panelHeight = $('.ui-panel-open').height(),
                        pageHeight = $('.ui-page-active').height();
                    if (panelHeight > pageHeight) {
                        $('.ui-page-active').height(panelHeight);
                    }
                });
                this.clear();
            },


            create: function (callback) {

                var that = this;
                this.set('creatingPromo', true);
                Mist.ajax.POST('/promo_codes', {
                    'plans': this.newPromoPlans,
                    'title': this.newPromoTitle,
                    'max_users': parseInt(this.newPromoMaxUsers),
                    'discount': parseInt(this.newPromoDiscount),
                    'duration': parseInt(this.newPromoDuration),
                    'expiration': this.newPromoExpiration,
                    'stripe_coupon': this.newPromoUseStripe,
                    'send_to_purchase': this.newPromoSendToPurchase
                }).success(function (promo) {
                    Mist.promosController.content.addObject(Promo.create(promo));
                    Mist.promosController.trigger('onPromoListChange');
                }).error(function (message) {
                    Mist.notificationController.notify('Failed to create promo: ' + message);
                }).complete(function (success, promo) {
                    if (success) that.close();
                    that.set('creatingPromo', false)
                    if (callback) callback(success, promo);
                });
            },


            clear: function () {

                this.set('newPromoPlan', null)
                    .set('newPromoTitle', null)
                    .set('newPromoMaxUsers', null)
                    .set('newPromoDiscount', null)
                    .set('newPromoDuration', null)
                    .set('newPromoUseStripe', true)
                    .set('newPromoExpiration', null)
                    .set('newPromoSendToPurchase', false);

                var d = new Date();
                this.set('newPromoDay', d.getDate())
                    .set('newPromoMonth', d.getMonth() + 1)
                    .set('newPromoYear', d.getFullYear());

                this.set('newPromoHasBasic', false)
                    .set('newPromoHasStartup', false)
                    .set('newPromoHasEnterprise', false);

                this.set('creatingPromo', false);

                $('#stripe-toggle').val('Yes').slider('refresh');

                this.newPromoObserver();
            },


            close: function () {
                $('#create-promo-panel').panel('close');
                this.clear();
            },


            //
            //
            //  Observers
            //
            //


            discountObserver: function () {
                if (this.newPromoDiscount > 100)
                    this.set('newPromoDiscount', 100);
            }.observes('newPromoDiscount'),


            newPromoUseStripeObserver: function () {
                if (!this.newPromoUseStripe)
                    this.set('newPromoDiscount', 100);
            }.observes('newPromoUseStripe'),


            newPromoPlanObserver: function () {
                var newPromoPlans = [];

                if (this.newPromoHasBasic)
                    newPromoPlans.push('Basic');

                if (this.newPromoHasStartup)
                    newPromoPlans.push('Startup');

                if (this.newPromoHasEnterprise)
                    newPromoPlans.push('Enterprise');

                this.set('newPromoPlans', newPromoPlans.length ? newPromoPlans : null);
            }.observes('newPromoHasBasic', 'newPromoHasStartup', 'newPromoHasEnterprise'),


            newPromoObserver: function () {
                var ready = false;
                if (this.newPromoTitle) {
                    this.set('newPromoTitle', this.newPromoTitle.replace(/ /g, ''));
                }
                if (this.newPromoPlans && this.newPromoTitle && this.newPromoMaxUsers && this.newPromoDiscount &&
                    this.newPromoDuration && this.newPromoExpiration) {
                    ready = true;
                }
                this.set('newPromoReady', ready);
            }.observes('newPromoPlans',
                'newPromoTitle',
                'newPromoMaxUsers',
                'newPromoDiscount',
                'newPromoDuration',
                'newPromoExpiration'),


            expirationObserver: function () {

                var day = parseInt(this.newPromoDay);
                var month = parseInt(this.newPromoMonth);
                var year = parseInt(this.newPromoYear);

                // Don't you just love stackoverflow snippets that don't make any sence?? :)
                var date = new Date();

                // Number of days bettween today and selected date
                var dateDelta = Math.ceil(((new Date(year, month - 1, day)).getTime() - date.getTime()) /
                    (86400000));

                // Number of days of the selected month
                var daysOfMonth = Math.round((new Date(year, month, 1) - new Date(year, month - 1, 1)) /
                    (86400000));


                // Make sure day is within range
                if (day > daysOfMonth) {
                    this.set('newPromoDay', daysOfMonth);
                    return;
                }

                // Make sure month is within range
                if (month > 12) {
                    this.set('newPromoMonth', 12);
                    return;
                }

                // Update timeFromNow label
                if (dateDelta >= 30) {
                    this.set('timeFromNow', Math.ceil(dateDelta / 30).toString() + ' months');
                    if (dateDelta % 30 == 0) {
                        this.set('timeFromNow', this.timeFromNow + ' from now');
                    } else {
                        this.set('timeFromNow', this.timeFromNow + ' and ' + (dateDelta % 30).toString() +
                            ' days from now');
                    }
                } else {
                    this.set('timeFromNow', dateDelta.toString() + ' days from now');
                }

                // Invalid expiration date
                if (dateDelta < 0) {
                    this.set('newPromoExpiration', null);
                    return;
                }

                // Set up expiration object
                this.set('newPromoExpiration', {
                    day: day,
                    month: month,
                    year: year
                });

            }.observes('newPromoDay', 'newPromoMonth', 'newPromoYear')
        });
    }
);
