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
            country: COUNTRY,
            number_of_people: NUMBER_OF_PEOPLE,
            number_of_servers: NUMBER_OF_SERVERS,
            firstName: FIRST_NAME,
            lastName: LAST_NAME,
            company_name: COMPANY_NAME,
            credit_card: CARD,
            logout: true,
            mon_count: MON_COUNT,
            allowed_machines: 0,
            selected_plan: [],

            didInsertElement: function() {
                if (CARD) {
                    $('#current-card').val('****-****-****-' + CARD);
                }
                if (Mist.current_plan['title']) {
                    if (!(Mist.current_plan['has_expired'])) {
                        if (Mist.current_plan['title'] == 'Enterprise') {
                            $('a.Basic').text('Downgrade');
                            $('a.Startup').text('Downgrade');
                        } else if (Mist.current_plan['title'] == 'Startup') {
                            $('a.Basic').text('Downgrade');
                            $('a.Enterprise').text('Upgrade');
                        } else if (Mist.current_plan['title'] == 'Basic') {
                            $('a.Startup').text('Upgrade');
                            $('a.Enterprise').text('Upgrade');
                        }
                        $('tr.' + Mist.current_plan['title']).addClass('current-plan');
                        if (!(Mist.current_plan['isTrial'])) {
                            $('a.' + Mist.current_plan['title']).addClass('ui-disabled');
                        } else {
                            $('tr.' + Mist.current_plan['title'] + ' td.name').text(Mist.current_plan['title'] + ' (trial)');
                        }
                        $('a.' + Mist.current_plan['title']).text('Your plan');
                        $('a.' + Mist.current_plan['title']).addClass('ui-disabled');
                    } else {
                        $('tr.Free').addClass('current-plan');
                        $('a.Free').addClass('ui-disabled');
                        $('a.Free').text('Your Plan');
                    }
                } else {
                    $('tr.Free').addClass('current-plan');
                    $('a.Free').addClass('ui-disabled');
                    $('a.Free').text('Your Plan');
                    $('a.Startup.account-trial').show();
                    $('td.pricing.Startup').append(', Free trial for one month (no credit card required)');
                }
                if (Mist.current_plan['expiration']) {
                    var d = new Date(Mist.current_plan['expiration']*1000);
                    var curr_date = d.getDate();
                    var curr_month = d.getMonth() + 1; //Months are zero based
                    var curr_year = d.getFullYear();
                    var prettyDate = curr_date + "/" + curr_month + "/" + curr_year;
                    $('tr.' + Mist.current_plan['title'] + ' td.name').text(Mist.current_plan['title'] + ' (expires on ' + prettyDate + ')');
                    $('a.Free').addClass('ui-disabled');
                }
                if (COUNTRY) {
                    $('#details-country').val(COUNTRY);
                }
                if (NUMBER_OF_PEOPLE) {
                    $('#details-number_of_people').val(NUMBER_OF_PEOPLE);
                }
                if (NUMBER_OF_SERVERS) {
                    $('#details-number_of_servers').val(NUMBER_OF_SERVERS);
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
                    contentType: "application/json",
                    dataType: "json",
                    headers: { "cache-control": "no-cache" },
                    data: JSON.stringify(payload),
                    success: function(result) {
                        var d = new Date(result['expiration']*1000);
                        var curr_date = d.getDate();
                        var curr_month = d.getMonth() + 1; //Months are zero based
                        var curr_year = d.getFullYear();
                        var prettyDate = curr_date + "/" + curr_month + "/" + curr_year;
                        $('tr.' + Mist.current_plan['title'] + ' td.name').text(Mist.current_plan['title'] + ' (expires on ' + prettyDate +')');
                        Mist.current_plan = result;
                        $('#cancel-dialog .ajax-loader').hide();
                        $('#cancel-dialog button').button('enable');
                        $('a.account-plan span.ui-btn-text').text('Upgrade');
                        $('a.Free span.ui-btn-text').text('Your plan');
                        $('a.Free').addClass('ui-disabled');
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

            closePasswordDialog: function(){
                $('#current-password').val('');
                $('#new-password').val('');
                $('#repeat-password').val('');
        	    $('#change-password-dialog').popup('close');
            },

            openPasswordDialog: function(){
                $("#change-password-dialog").popup('open', {transition: 'pop'});
            },

            openCardDialog: function(){
                $("#change-card-dialog").popup('option', 'positionTo', '#change-card').popup("open", {transition: 'pop'});
            },

            closeCardDialog: function() {
                $("#change-card-dialog").popup('close');
            },

            submitNewCard: function() {
                var token = function(res){

                    $('div.pending-plan h1').text('Updating card details');
                    $('div.pending-plan').show();

                    var payload = {
                        "token": res.id
                    };
                    $.ajax({
                        url: '/card',
                        type: "POST",
                        dataType: "json",
                        headers: { "cache-control": "no-cache" },
                        data: JSON.stringify(payload),
                        success: function(result) {
                            $('div.pending-plan').hide();
                            Mist.notificationController.notify('Card succesfully updated');
                            $('#current-card').val('****-****-****-' + result);
                        },
                        error: function(jqXHR, textstate, errorThrown){
                            $('div.pending-plan').hide();
                            Mist.notificationController.notify('Error: ' + jqXHR['responseText']);
                        }
                    });
                };

                StripeCheckout.open({
                    key:         STRIPE_PUBLIC_KEY,
                    name:        'mist.io',
                    description: 'Update credit card',
                    panelLabel:  'Update Card',
                    token:       token
                });
            },

            submitPassword: function(){
                if (!($('#current-password').val() && $('#new-password').val() && $('#repeat-password').val())) {
                    Mist.notificationController.notify('Error: Password is empty');
                    $('#current-password').focus();
                } else if ($('#new-password').val() !== $('#repeat-password').val()) {
                    Mist.notificationController.notify('Error: Passwords do not mach');
                    $('#new-password').focus();
                } else if ($('#new-password').val().length < 6) {
                    Mist.notificationController.notify('Error: Password too short');
                    $('#new-password').focus();
                } else if (((!($('#new-password').val().match(/([0-9])/))) && (!($('#new-password').val().match(/([!,%,&,@,#,$,^,*,?,_,~])/)))) || (!($('#new-password').val().match(/([a-zA-Z])/)))) {
                    Mist.notificationController.notify('Error: Password should have at least one special character or number and a letter');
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
                            $('#current-password').val('');
                            $('#new-password').val('');
                            $('#repeat-password').val('');
                            $('#change-password-dialog').popup('close');
                        },
                        error: function(jqXHR, textstate, errorThrown){
                            Mist.notificationController.notify('Error: ' + jqXHR['responseText']);
                            $('#change-password-dialog .ajax-loader').hide();
                            $('#change-password-ok').removeClass('ui-disabled');
                        }
                    });
                 }
            },

            saveDetails: function(){
                $('#details-first-name-required').hide();
                $('#details-last-name-required').hide();
                $('#details-company-required').hide();
                $('#details-country-required').hide();
                $('#details-number_of_people-required').hide();
                $('#details-number_of_servers-required').hide();
                if ($('#details-user-first-name').val() && $('#details-user-last-name').val() && $('#details-company-name').val() && $('#details-country').val() && $('#details-number_of_people').val() && $('#details-number_of_servers').val()) {
                    $('#account-details .ajax-loader').show();
                    $('#save-details').addClass('ui-disabled');
                    var payload = {
                        "action": 'update_details',
                        "first_name": $('#details-user-first-name').val(),
                        "last_name": $('#details-user-last-name').val(),
                        "company_name": $('#details-company-name').val(),
                        "country": $('#details-country').val(),
                        "number_of_servers": $('#details-number_of_servers').val(),
                        "number_of_people": $('#details-number_of_people').val()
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
                    if (!($('#details-user-first-name').val())) {
                        $('#details-user-first-name').focus();
                        $('#details-first-name-required').show();
                    } else if (!($('#details-user-last-name').val())) {
                        $('#details-user-last-name').focus();
                        $('#details-last-name-required').show();
                    } else if (!($('#details-company-name').val())) {
                        $('#details-company-name').focus();
                        $('#details-company-required').show();
                    } else if (!($('#details-country').val())) {
                        $('#details-country').focus();
                        $('#details-country-required').show();
                    } else if (!($('#details-number_of_servers').val())) {
                        $('#details-number_of_servers').focus();
                        $('#details-number_of_servers-required').show();
                    } else if (!($('#details-number_of_people').val())) {
                        $('#details-number_of_people').focus();
                        $('#details-number_of_people-required').show();
                    }
                }
            },

            getTrial: function(plan){
                $('#details-first-name-required').hide();
                $('#details-last-name-required').hide();
                $('#details-company-required').hide();
                if ($('#details-user-first-name').val() && $('#details-user-last-name').val() && $('#details-company-name').val() && $('#details-country').val() && $('#details-number_of_people').val() && $('#details-number_of_servers').val()) {
                    var payload = {
                        "action": 'get_trial',
                        "plan": plan.title,
                        "first_name": $('#details-user-first-name').val(),
                        "last_name": $('#details-user-last-name').val(),
                        "company_name": $('#details-company-name').val(),
                        "country": $('#details-country').val(),
                        "number_of_servers": $('#details-number_of_servers').val(),
                        "number_of_people": $('#details-number_of_people').val()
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
                            $('tr.' + plan.title).addClass('current-plan');
                            $('tr.Free').removeClass('current-plan');
                            $('#subscription-plans a.Free').removeClass('ui-disabled');
                            $('#subscription-plans a.Free span.ui-btn-text').text('Downgrade');
                            $('#subscription-plans a.Startup span.ui-btn-text').text('Your plan');
                            $('a.Basic span.ui-btn-text').text('Downgrade');
                            $('a.Enterprise span.ui-btn-text').text('Upgrade');
                            $('tr.' + plan.title + ' td.name').text(plan.title + ' (trial)');
                            $('tr.' + plan.title + ' td.pricing').text(plan.price);
                            $('a.' + plan.title + '.account-trial').hide();
                            Mist.current_plan = result;
                        },
                        error: function(jqXHR, textstate, errorThrown) {
                            Mist.notificationController.notify(jqXHR.responseText);
                            $('#subscription-plans tr.' + plan.title + ' .ajax-loader').hide();
                            $('#subscription-plans a.' + plan.title).removeClass('ui-disabled');
                        }
                    });
                } else {
                    if (!($('#details-user-first-name').val())) {
                        $('#details-user-first-name').focus();
                        $('#details-first-name-required').show();
                    } else if (!($('#details-user-last-name').val())) {
                        $('#details-user-last-name').focus();
                        $('#details-last-name-required').show();
                    } else if (!($('#details-company-name').val())) {
                        $('#details-company-name').focus();
                        $('#details-company-required').show();
                    } else if (!($('#details-country').val())) {
                        $('#details-country').focus();
                        $('#details-country-required').show();
                    } else if (!($('#details-number_of_servers').val())) {
                        $('#details-number_of_servers').focus();
                        $('#details-number_of_servers-required').show();
                    } else if (!($('#details-number_of_people').val())) {
                        $('#details-number_of_people').focus();
                        $('#details-number_of_people-required').show();
                    }
                }
            },

            cancelChangePlan: function() {
                $("#change-plan-dialog").popup('close');
            },

            confirmChangePlan: function() {
                var that = this;
                this.purchase(that.selected_plan);
            },

            updatePlanUI: function(plan){
                $('#payment-form').find('#submit-card').removeClass('ui-disabled');
                $('#subscription-plans tr.' + plan.title + ' .ajax-loader').hide();
                $('tr.current-plan a').removeClass('ui-disabled');
                $('tr.current-plan').removeClass('current-plan');
                $('tr.' + plan.title).addClass('current-plan');
                $('tr.' + plan.title + ' td.name').text(plan.title);
                $('a.account-plan').show();
                $('a.' + plan.title + ' span.ui-btn-text').text('Your plan');
                $('a.' + plan.title).addClass('ui-disabled');
                $('div.pending-plan').hide();
                $('a.Free span.ui-btn-text').text('Downgrade');
                $('a.Free').removeClass('ui-disabled');
                if (plan.title == 'Enterprise') {
                    $('a.Basic span.ui-btn-text').text('Downgrade');
                    $('a.Startup span.ui-btn-text').text('Downgrade');
                } else if (plan.title == 'Startup') {
                    $('a.Basic span.ui-btn-text').text('Downgrade');
                    $('a.Enterprise span.ui-btn-text').text('Upgrade');
                } else if (plan.title == 'Basic') {
                    $('a.Startup span.ui-btn-text').text('Upgrade');
                    $('a.Enterprise span.ui-btn-text').text('Upgrade');
                }
            },

            purchase: function(plan){
                var that = this;
                if (CARD) {
                    $('#change-plan-dialog .ajax-loader').show();
                    $('#change-plan-dialog button').button('disable');
                    $('#change-plan-dialog button').button('refresh');
                    var payload = {
                        "plan": plan.title
                    };
                    $.ajax({
                        url: '/purchase',
                        type: "POST",
                        dataType: "json",
                        headers: { "cache-control": "no-cache" },
                        data: JSON.stringify(payload),
                        success: function(result) {
                            $('#change-plan-dialog .ajax-loader').hide();
                            $("#change-plan-dialog").popup('close');
                            that.updatePlanUI(plan);
                            $('#change-plan-dialog button').button('enable');
                            $('#change-plan-dialog button').button('refresh');
                            Mist.set('current_plan', result);
                        },
                        error: function(jqXHR, textstate, errorThrown){
                            $('#change-plan-dialog .ajax-loader').hide();
                            $("#change-plan-dialog").popup('close');
                            $('div.pending-plan').hide();
                            $('#change-plan-dialog button').button('enable')
                            $('#change-plan-dialog button').button('refresh')
                            Mist.notificationController.notify('Error: ' + jqXHR['responseText']);
                            $('#payment-form').find('#submit-card').removeClass('ui-disabled');
                        }
                    });
                } else {
                    var token = function(res){
                        $('div.pending-plan h1').text('Updating plan');
                        $('div.pending-plan').show();

                        var payload = {
                            "token": res.id,
                            "plan": plan.title
                        };
                        $.ajax({
                            url: '/purchase',
                            type: "POST",
                            dataType: "json",
                            headers: { "cache-control": "no-cache" },
                            data: JSON.stringify(payload),
                            success: function(result) {
                                that.updatePlanUI(plan);
                                Mist.set('current_plan', result);
                            },
                            error: function(jqXHR, textstate, errorThrown){
                                $('div.pending-plan').hide();
                                Mist.notificationController.notify('Error: ' + jqXHR['responseText']);
                                $('#payment-form').find('#submit-card').removeClass('ui-disabled');
                            }
                        });
                    };
                    StripeCheckout.open({
                        key:         STRIPE_PUBLIC_KEY,
                        address:     true,
                        amount:      plan.price.split('$')[0] * 100,
                        currency:    'usd',
                        name:        'mist.io',
                        description: plan.title,
                        panelLabel:  'Checkout',
                        token:       token
                    });
                }
            },

            checkPurchase: function(plan) {
                $('div.pending-plan h1').text('Checking Monitoring');
                $('div.pending-plan').show();
                if (JSON.stringify(Mist.current_plan) === "{}") {
                    $('div.pending-plan').hide();
                    this.purchase(plan);
                }else{
                    var that = this;
                    $.ajax({
                        url: '/get_monitored',
                        type: "GET",
                        dataType: "json",
                        headers: { "cache-control": "no-cache" },
                        success: function(result) {
                            $('div.pending-plan').hide();
                            if (result > plan.machine_limit) {
                                $('div.pending-plan').hide();
                                that.set('allowed_machines', plan.machine_limit);
                                $('#prompt-dialog').popup('open');
                            } else {
                                if (CARD) {
                                    $('#change-plan-dialog').popup('open');
                                    that.set('selected_plan', plan);
                                } else {
                                    that.purchase(plan);
                                }
                            }
                        },
                        error: function(jqXHR, textstate, errorThrown){
                            $('div.pending-plan').hide();
                            that.set('allowed_machines', plan.machine_limit);
                            $('#prompt-dialog').popup('open');
                        }
                    });
                }
            },

            closePrompt: function(){
                $('#prompt-dialog').popup('close');
            },

            template: Ember.Handlebars.compile(home_html)
        });
    }
);
