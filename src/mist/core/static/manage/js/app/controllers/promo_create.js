define('app/controllers/promo_create', ['app/models/promo', 'ember'],
    /**
     *  Promo Create Controller
     *
     *  @returns Class
     */
    function(Promo) {
        return Ember.ArrayController.extend({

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

            clear: function() {
                this.set('newPromoPlan', null);
                this.set('newPromoTitle', null);
                this.set('newPromoMaxUsers', null);
                this.set('newPromoDiscount', null);
                this.set('newPromoDuration', null);
                this.set('newPromoUseStripe', true);
                this.set('newPromoExpiration', null);
                this.set('newPromoSendToPurchase', false);
                
                var d = new Date();
                this.set('newPromoDay', d.getDate());
                this.set('newPromoMonth', d.getMonth());
                this.set('newPromoYear', d.getFullYear());
                
                this.set('newPromoHasBasic', false);
                this.set('newPromoHasStartup', false);
                this.set('newPromoHasEnterprise', false);
                
                $('#stripe-toggle').val('Yes').slider('refresh');
                
                this.newPromoObserver();
            },


            open: function() {
                // In case page is scrolled, opening the
                // panel introduces an unpleasant view.
                // Scrolling to top fixes that
                $('.ui-page-active').animate({scrollTop:0}, 'slow');
                $('#create-promo-panel .ui-panel-inner').animate({scrollTop:0}, 'slow');
                $('#create-promo-panel').panel('open');
                $('.ui-panel-dismiss-position-right').css('right',($('.ui-panel-position-right.ui-panel-open').width()));
                Ember.run.next(function(){
                    var panelHeight = $('.ui-panel-open').height(), 
                        pageHeight = $('.ui-page-active').height();
                    if ( panelHeight > pageHeight) {
                        $('.ui-page-active').height(panelHeight);
                    }
                });
            },

            expirationObserver: function() {
                // Preparation....
                var day = parseInt(this.newPromoDay);
                var month = parseInt(this.newPromoMonth);
                var year = parseInt(this.newPromoYear);
                
                /* There is no need for you to understand how this shit works. The first gets the number of
                 * days bettween today and the expiration date. The second gets the number of days in the
                 * expiration's date month.
                 */
                var date = new Date();
                var dateDelta = Math.ceil(((new Date(year, month, day)).getTime() - date.getTime()) / (86400000));  // 1000 * 60 * 60 * 24
                var daysOfMonth = Math.round((new Date(year, month, 1) - new Date(year, month - 1, 1)) / (86400000));

                // Upper date limit
                if (day > daysOfMonth) {
                    this.set('newPromoDay', daysOfMonth);
                    return;
                }
                if (month > 12) {
                    this.set('newPromoMonth', 12);
                    return;
                }
                
                // Update timeFromNow
                if (dateDelta >= 30) {
                    this.set('timeFromNow', Math.ceil(dateDelta / 30).toString() + ' months');
                    if (dateDelta % 30 == 0) {
                        this.set('timeFromNow', this.timeFromNow + ' from now');
                    } else {
                        this.set('timeFromNow', this.timeFromNow + ' and ' + (dateDelta % 30).toString() + ' days from now');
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
                
            }.observes('newPromoDay', 'newPromoMonth', 'newPromoYear'),

            discountObserver: function() {
                if (this.newPromoDiscount > 100) {
                    this.set('newPromoDiscount', 100);
                }
            }.observes('newPromoDiscount'),

            addPromo: function() {
                
                var payload = {
                    'plans' : this.newPromoPlans,
                    'title' : this.newPromoTitle,
                    'max_users' : parseInt(this.newPromoMaxUsers),
                    'discount' : parseInt(this.newPromoDiscount),
                    'duration' : parseInt(this.newPromoDuration),
                    'expiration' : this.newPromoExpiration,
                    'stripe_coupon': this.newPromoUseStripe,
                    'send_to_purchase': this.newPromoSendToPurchase
                };
                
                var that = this;
                $('#dialog-add-promo .ajax-loader').show();
                $.ajax({
                    url: '/promo_codes',
                    type: 'POST',
                    contentType: 'application/json',
                    dataType: 'json',
                    headers: { 'cache-control': 'no-cache' },
                    data: JSON.stringify(payload),
                    success: function(data) {
                        $('#dialog-add-promo .ajax-loader').hide();
                        Mist.promosController.pushObject(Promo.create(data));
                        $('#dialog-add-promo').hide();
                        $('#dialog-add-promo').popup('close');
                        Ember.run.next(function() {
                            try {
                                $('#promos-list').listview();
                                Ember.run.next(function() {
                                    $('#promos-list').listview('refresh');
                                });
                            } catch (e) {}
                        });
                    },
                    error: function(jqXHR) {
                        $('#dialog-add-promo .ajax-loader').hide();
                        alert(jqXHR.responseText);
                    }
                });
            },

            newPromoPlanObserver: function() {
                var newPromoPlans = [];
                if (this.newPromoHasBasic) {
                    newPromoPlans.push('Basic');
                }
                if (this.newPromoHasStartup) {
                    newPromoPlans.push('Startup');
                }
                if (this.newPromoHasEnterprise) {
                    newPromoPlans.push('Enterprise');
                }
                this.set('newPromoPlans', newPromoPlans.length ? newPromoPlans : null);
            }.observes('newPromoHasBasic', 'newPromoHasStartup', 'newPromoHasEnterprise'),

            newPromoObserver: function() {
                var ready = false;
                if (this.newPromoTitle) {
                    this.set('newPromoTitle', this.newPromoTitle.replace(/ /g,''));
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
                       'newPromoExpiration')
        });
    }
);