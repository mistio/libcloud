define('app/controllers/promo_add', [
    'app/models/promo',
    'ember'
    ],
    /**
     * Promo Add Controller
     *
     * @returns Class
     */
    function(Promo) {
        return Ember.ArrayController.extend({

            newPromoReady: null,
            newPromoPlan: null,
            newPromoTitle: null,
            newPromoMaxUsers: null,
            newPromoDiscount: null,
            newPromoDuration: null,
            newPromoExpiration: null,

            newPromoDay: null,
            newPromoMonth: null,
            newPromoYear: null,
            timeFromNow: null,
            generatedTitle: null,
            randomNumber: null,

            clear: function() {
                this.set('newPromoPlan', '');
                this.set('newPromoTitle', '');
                this.set('newPromoMaxUsers', '');
                this.set('newPromoDiscount', '');
                this.set('newPromoDuration', '');
                this.set('newPromoExpiration', '');
                
                var d = new Date();
                this.set('newPromoDay', d.getDate());
                this.set('newPromoMonth', d.getMonth());
                this.set('newPromoYear', d.getFullYear());
                
                this.set('randomNumber',  Math.floor((Math.random()*8999)+1000));
                
                $('#select-plan-colapsible').trigger('collapse');
                $('#select-plan-colapsible span.ui-btn-text').text('Select plan');
                
                this.newPromoObserver();
            },

            expirationObserver: function() {
                // Preparation....
                var day = parseInt(this.newPromoDay);
                var month = parseInt(this.newPromoMonth - 1); // For some reason months are counted from 0. Whatever!
                var year = parseInt(this.newPromoYear);
                
                /* There is no need for you to understand how
                 * this shit works. The first gets the number of
                 * days bettween today and the expiration date.
                 * The second gets the number of days in the
                 * expirations' date month.
                 */
                var date = new Date();
                var dateDelta = Math.round(((new Date(year, month, day)).getTime() - date.getTime()) / (86400000));  // 1000 * 60 * 60 * 24
                var daysOfMonth = Math.round((new Date(year, month + 1, 1) - new Date(year, month, 1)) / (86400000));
                
                // Upper date limit
                if (day > daysOfMonth) { 
                    this.set('newPromoDay', daysOfMonth);
                }
                if (month > 12) { 
                    this.set('newPromoMonth', 12);
                }
                
                // Update timeFromNow
                if (dateDelta >= 30) {
                    this.set('timeFromNow', Math.ceil(dateDelta / 30).toString() + 'months');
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
                    month: month + 1,
                    year: year
                });
                
            }.observes('newPromoDay', 'newPromoMonth', 'newPromoYear'),

            discountObserver: function() {
                if (this.newPromoDiscount > 100) {
                    this.set('newPromoDiscount', 100);
                }
            }.observes('newPromoDiscount'),

            addPromo: function() {
                alert('Add a promo, congrats, yada yada yada');
                return;
                var payload = { 
                    'promo_code': this.newPromoTitle,
                    'expiration': this.newPromoExpiration,
                    'duration': this.newPromoDuration,
                    'users': this.newPromoMaxUsers
                };
                var that = this;
                $('#dialog-add-promo .ajax-loader').show();
                $.ajax({
                    url: '/promo_code',
                    type: 'POST',
                    contentType: "application/json",
                    dataType: 'json',
                    headers: { "cache-control": "no-cache" },
                    data: JSON.stringify(payload),
                    success: function(result) {
                        $('#dialog-add-promo .ajax-loader').hide();
                        Mist.promosController.pushObject(Promo.create(result));
                        Ember.run.next(function() {
                            $.mobile.changePage('#promos');
                            Ember.run.next(function() {
                                $('#promos-list').listview('refresh');
                            });
                        });
                    },
                    error: function(jqXHR, textstate, errorThrown) {
                        $('#dialog-add-promo .ajax-loader').hide();
                        alert(jqXHR.responseText);
                    }
                });
            },

            newPromoObserver: function() {
                try {
                    this.set('generatedTitle', this.newPromoTitle +
                                               '_P' + this.newPromoPlan.charAt(0) +
                                               'DC' + this.newPromoDiscount.toString() +
                                               'DU' + this.newPromoDuration.toString() +
                                               'MU' + this.newPromoMaxUsers.toString() +
                                               '_' + this.randomNumber.toString()
                    );
                } catch (e) {}
                
                var ready = false;
                if (this.newPromoPlan && this.newPromoTitle && this.newPromoMaxUsers && this.newPromoDiscount &&
                    this.newPromoDuration && this.newPromoExpiration) {
                        ready = true;
                }
                this.set('newPromoReady', ready);
            }.observes('newPromoPlan',
                       'newPromoTitle',
                       'newPromoMaxUsers',
                       'newPromoDiscount',
                       'newPromoDuration',
                       'newPromoExpiration')
        });
    }
);