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

            clear: function() {
                this.set('newPromoPlan', null);
                this.set('newPromoTitle', null);
                this.set('newPromoMaxUsers', null);
                this.set('newPromoDiscount', null);
                this.set('newPromoDuration', null);
                this.set('newPromoExpiration', null);
                
                var d = new Date();
                this.set('newPromoDay', d.getUTCDate());
                this.set('newPromoMonth', d.getUTCMonth());
                this.set('newPromoYear', d.getUTCFullYear());
                
                $('#select-plan-colapsible').trigger('collapse');
                $('#select-plan-colapsible').collapsible('option', 'collapsedIcon', 'arrow-d');
            },

            expirationObserver: function() {
                // Upper date limit
                if (this.newPromoDay > 31) { this.set('newPromoDay', 31); }
                if (this.newPromoMonth > 12) { this.set('newPromoMonth', 12); }
                
                // Update timeFromNow
                var date1 = new Date();
                var date2 = new Date(this.newPromoYear, this.newPromoMonth, this.newPromoDay);
                var timeDiff = date2.getTime() - date1.getTime();
                var diffDays = Math.ceil(timeDiff / (1000 * 3600 * 24));
                
                if (diffDays >= 30) {
                    if (diffDays % 30 == 0) {
                        this.set('timeFromNow', Math.ceil(diffDays / 30).toString() + ' months from now');
                    } else {
                        this.set('timeFromNow', Math.ceil(diffDays / 30).toString() + ' months and ' + (diffDays % 30).toString() + ' days from now');
                    }
                } else {
                    this.set('timeFromNow', diffDays.toString() + ' days from now');
                }
                
                if (diffDays < 0) {
                    this.set('newPromoExpiration', null);
                    return;
                }
                // Set up expiration object
                this.set('newPromoExpiration', {
                    day: this.newPromoDay,
                    month: this.newPromoMonth,
                    year: this.newPromoYear
                });
            }.observes('newPromoDay', 'newPromoMonth', 'newPromoYear'),

            discountObserver: function() {
                if (this.newPromoDiscount > 100) { this.set('newPromoDiscount', 100); }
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