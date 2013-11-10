define('app/views/add_promo_code_dialog', [
    'app/models/promo',
    'text!app/templates/add_promo_code_dialog.html',
    'ember'
    ],
    /**
     *
     * Add promo code dialog
     *
     * @returns Class
     */
    function(Promo, add_promo_code_dialog_html) {
        return Ember.View.extend({
            tagName: false,

            init: function() {
                this._super();
                // cannot have template in home.pt as pt complains
                this.set('template', Ember.Handlebars.compile(add_promo_code_dialog_html));
            },

            backPromoDialog: function() {
                $.mobile.changePage('#promos');
            },

            savePromo: function() {

                if (!($('#promo-title').val())) {
                    $('#promo-title').focus();
                    return false;
                }
                
                if (!($('#promo-limit').val())) {
                    $('#promo-limit').focus();
                    return false;
                }

                if (!($('#promo-expiration').val())) {
                    $('#promo-expiration').focus();
                    return false;
                }

                if (!($('#promo-duration').val())) {
                    $('#promo-duration').focus();
                    return false;
                }

                if (!($('#promo-users').val())) {
                    $('#promo-users').focus();
                    return false;
                }
                                
                var payload = { 
                    'promo_code': $('#promo-title').val(),
                    'machine_limit': $('#promo-limit').val(),
                    'expiration': $('#promo-expiration').val(),
                    'duration': $('#promo-duration').val(),
                    'users': $('#promo-users').val()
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
            }
        });
    }
);
