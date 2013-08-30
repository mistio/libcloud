define('app/views/home', [
    'text!app/templates/home.html', 'ember'],
    /**
     *
     * Home page
     *
     * @returns Class
     */
    function(home_html) {
        return Ember.View.extend({
            gravatarURL: 'https://www.gravatar.com/avatar/'+md5(EMAIL)+'?d=blank&s=40',
            email: EMAIL,
            name: NAME,
            company_name: COMPANY_NAME,
            logout: true,

            didInsertElement: function() {
                if (Mist.current_plan['title']) {
                    if (!(Mist.current_plan['has_expired'])) {
                        $('a.' + Mist.current_plan['title']).hide();
                        $('a.' + Mist.current_plan['title']).addClass('ui-disabled');
                        $('tr.' + Mist.current_plan['title']).addClass('current-plan');
                        $('tr.' + Mist.current_plan['title'] + ' .cancel-plan').css('display', 'block');
                    }                                          
                } else {
                    $('a.Basic').text('Try it!');
                    $('td.pricing.Basic').text('Free trial (no credit card required)');
                }
            },

            selectPlan: function(plan) {
                $('.select-plan-collapsible').collapsible('option','collapsedIcon','check');
                $('.select-plan-collapsible span.ui-btn-text').text(plan.title + ' ' + plan.price);
                $('.select-plan-collapsible').trigger('collapse');
                return false;
            },

            confirmCancelation: function(){
                $('#cancel-dialog .ajax-loader').show();
                $('#cancel-dialog button').button('disable');
                var payload = {
                    "action": 'cancel_plan'
                };
                $.ajax({
                    url: '/account',
                    type: "POST",
                    dataType: "json",
                    headers: { "cache-control": "no-cache" },
                    data: JSON.stringify(payload),
                    success: function(result) {
                        $('tr.' + Mist.current_plan['title'] + ' .cancel-plan').hide();
                        $('a.' + Mist.current_plan['title'] + '.account-plan').show();
                        $('a.' + Mist.current_plan['title'] + '.account-plan').removeClass('ui-disabled');
                        $('tr.' + Mist.current_plan['title']).removeClass('current-plan');
                        Mist.current_plan['has_expired'] = true;
                        $('#cancel-dialog .ajax-loader').hide();
                        $('#cancel-dialog button').button('enable');
                        $('#cancel-dialog').popup('close');
                    },
                    error: function(jqXHR, textstate, errorThrown){
                        $('#cancel-dialog button').button('enable');
                        $('#cancel-dialog .ajax-loader').hide();
                        Mist.notificationController.notify('Error: ' + jqXHR['responseText']);
                    }
                });
            },

            rejectCancelation: function(){
        	    $('#cancel-dialog').popup('close');
            },

            cancelPlan: function() {
        	    $('#cancel-dialog').popup('open');
            },

            openUserDialog: function(){
                $("#user-dialog").popup('option', 'positionTo', '#me-btn').popup("open", {transition: 'pop'});
            },

            openPasswordDialog: function(){
                $("#change-password-dialog").popup('option', 'positionTo', '#change-password').popup("open", {transition: 'pop'});
            },

            submitPurchase: function(){
                var $form = $('#payment-form');
                $form.find('#submit-card').addClass('ui-disabled');
                if (Stripe.card.validateCardNumber($('#card-number').val()) && Stripe.card.validateExpiry($('#card-month').val(), $('#card-year').val())) {
                    $('#purchase-dialog .ajax-loader').show();
                    Stripe.createToken($form, this.stripeResponseHandler);
                } else if (Stripe.card.validateExpiry($('#card-month').val(), $('#card-year').val())) {
                    $form.find('#submit-card').removeClass('ui-disabled');
                    Mist.notificationController.notify('Error: Invalid expiry date');
                } else {
                    Mist.notificationController.notify('Error: Invalid card number');
                    $form.find('#submit-card').removeClass('ui-disabled');
                }
            },

            stripeResponseHandler: function(status,response){
                var plan = $('.select-plan-collapsible span.ui-btn-text').text().split(' ')[0]
                if (status == 200) {
                   var payload = {
                        "token": response.id,
                        "plan": plan
                    };
                    $.ajax({
                        url: '/purchase',
                        type: "POST",
                        dataType: "json",
                        headers: { "cache-control": "no-cache" },
                        data: JSON.stringify(payload),
                        success: function(result) {
                            $('#purchase-dialog .ajax-loader').hide();
                            $('#payment-form').find('#submit-card').removeClass('ui-disabled');
                            $('#purchase-dialog').popup('close');
                            $('#subscription-plans tr.' + plan.title + ' .ajax-loader').hide();
                            $('tr.current-plan .ui-btn-text').text('Upgrade');
                            $('tr.current-plan a').removeClass('ui-disabled');
                            $('tr.current-plan').removeClass('current-plan');
                            $('tr.' + plan).addClass('current-plan');
                            $('a.' + plan + '.account-plan').hide();
                            $('tr.' + plan + ' a.cancel-plan').show();
                        },
                        error: function(jqXHR, textstate, errorThrown){
                            $('#purchase-dialog .ajax-loader').hide();
                            Mist.notificationController.notify('Error: ' + jqXHR['responseText']);
                            $('#payment-form').find('#submit-card').removeClass('ui-disabled');
                        }
                    });
                } else {
                    //handle error
                }
            },

            submitPassword: function(){
                if ($('#current-password').val() && $('#new-password').val() && $('#repeat-password').val()) {
                    if (!($('#current-password').val())) {
                        Mist.notificationController.notify('Error: Password is empty');
                        $('#current-password').focus();
                    } else if ($('#new-password').val() !== $('#repeat-password').val()) {
                        Mist.notificationController.notify('Error: Passwords do not mach');
                        $('#new-password').focus();
                    } else {
                        $('#change-password-dialog .ajax-loader').show();
                        $('#change-password-ok').addClass('ui-disabled');
                        var payload = {
                            "action": 'update_password', 
                            "current_password": $('#current-password').val(),
                            "password": $('#new-password').val()
                        };
                        $.ajax({
                            url: '/account',
                            type: "POST",
                            dataType: "json",
                            headers: { "cache-control": "no-cache" },
                            data: JSON.stringify(payload),
                            success: function(result) {
                                $('#change-password-dialog .ajax-loader').hide();
                                $('#change-password-ok').removeClass('ui-disabled');
                                $('#change-password-dialog').popup('close');
                            },
                            error: function(jqXHR, textstate, errorThrown){
                                Mist.notificationController.notify('Error: ' + jqXHR['responseText']);
                                $('#change-password-dialog .ajax-loader').hide();
                                $('#change-password-ok').removeClass('ui-disabled');
                                $('#change-password-dialog').popup('close');
                            }
                        });
                    }
                }
            },

            saveDetails: function(){
                $('#details-name-required').hide();
                $('#details-company-required').hide();
                if ($('#details-user-name').val() && $('#details-company-name').val()) {
                    $('#account-details .ajax-loader').show();
                    $('#save-details').addClass('ui-disabled');
                    var payload = {
                        "action": 'update_details', 
                        "name": $('#details-user-name').val(),
                        "company_name": $('#details-company-name').val()
                    };
                    $.ajax({
                        url: '/account',
                        type: "POST",
                        dataType: "json",
                        headers: { "cache-control": "no-cache" },
                        data: JSON.stringify(payload),
                        success: function(result) {
                            $('#account-details .ajax-loader').hide();
                            $('#save-details').removeClass('ui-disabled');
                        },
                        error: function(jqXHR, textstate, errorThrown){
                            Mist.notificationController.notify('Error: ' + jqXHR['responseText']);
                            $('#account-details .ajax-loader').hide();
                            $('#save-details').removeClass('ui-disabled');
                        }
                    });
                } else {
                    if (!($('#details-user-name').val())) {
                        $('#details-user-name').focus();
                        $('#details-name-required').show();
                    } else {
                        $('#details-company-name').focus();
                        $('#details-company-required').show();
                    }
                }
            },

            purchase: function(plan){
                if (!(Mist.current_plan['title']) && (plan.title == 'Basic')) {
                    //User asked for trial
                    $('#details-name-required').hide();
                    $('#details-company-required').hide();
                    if ($('#details-user-name').val() && $('#details-company-name').val()) {
                        var payload = {
                            "action": 'upgrade_plans', 
                            "plan": plan.title,
                            "name": $('#details-user-name').val(),
                            "company_name": $('#details-company-name').val()
                        };
                        $('#subscription-plans tr.' + plan.title + ' .ajax-loader').show();
                        $('#subscription-plans a.' + plan.title).addClass('ui-disabled');                        
                        $.ajax({
                            url: '/account',
                            type: "POST",
                            contentType: "application/json",
                            dataType: "json",
                            headers: { "cache-control": "no-cache" },
                            data: JSON.stringify(payload),
                            success: function(result) {
                                $('#subscription-plans tr.' + plan.title + ' .ajax-loader').hide();
                                $('a.' + plan.title).hide();
                                $('tr.' + plan.title + ' a.cancel-plan').show();
                                $('tr.' + plan.title).addClass('current-plan');
                            },
                            error: function(jqXHR, textstate, errorThrown) {
                                Mist.notificationController.notify(jqXHR.responseText);
                                $('#subscription-plans tr.' + plan.title + ' .ajax-loader').hide();
                                $('#subscription-plans a.' + plan.title).removeClass('ui-disabled');                                                        
                            }
                        });
                    } else {
                        if (!($('#details-user-name').val())) {
                            $('#details-user-name').focus();
                            $('#details-name-required').show();
                        } else {
                            $('#details-company-name').focus();
                            $('#details-company-required').show();
                        }
                    }
                } else {
                    $('#purchase-dialog').popup('open');
                    $('.select-plan-collapsible span.ui-btn-text').text(plan.title + ' ' + plan.price);
                }
            },

            template: Ember.Handlebars.compile(home_html)
        });
    }
);
