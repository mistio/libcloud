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
                        $('a.' + Mist.current_plan['title']).text('Current');
                        $('.' + Mist.current_plan['title']).addClass('ui-disabled');
                        $('.' + Mist.current_plan['title']).parent().addClass('current-plan');
                    }                                          
                } else {
                    $('a.Basic').text('Try it!');
                    $('a.Basic').parent().parent().find('.pricing').text('Free trial (no credit card required)');
                }
            },

            openUserDialog: function(){
                $("#user-dialog").popup('option', 'positionTo', '#me-btn').popup("open", {transition: 'pop'});
            },

            openPasswordDialog: function(){
                $("#change-password-dialog").popup('option', 'positionTo', '#change-password').popup("open", {transition: 'pop'});
            },

            saveDetails: function(){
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
                    error: function(request){
                        console.log('error');
                    }
                });
            },

            submitTrial: function(){
                if ($('#trial-user-name').val() && $('#trial-company-name').val()) {
                    var payload = {
                        "action": 'upgrade_plans', 
                        "plan": 'Basic',
                    };
                    $.ajax({
                        url: '/account',
                        type: "POST",
                        contentType: "application/json",
                        dataType: "json",
                        headers: { "cache-control": "no-cache" },
                        data: JSON.stringify(payload),
                        success: function(result) {
                            $('#trial-user-name').val('');
                            $('#trial-company-name').val('');
                            $("#trial-dialog").popup("close"); 
                        },
                        error: function(request){

                        }
                    });

                } else {
                    if (!($('#trial-user-name').val())) {
                        $('#trial-user-name').focus();
                    } else {
                        $('#trial-company-name').focus();
                    }
                }
            },

            purchase: function(plan){
                //TODO: Get Stripe callback and post success to backend
                if (!(Mist.current_plan['title']) && (plan.title == 'Basic')) {
                    $("#trial-dialog").popup("open", {transition: 'pop'});
                } else {
                    var token = function(res){
                        var $input = $('<input type=hidden name=stripeToken />').val(res.id);
                        $('form').append($input).submit();
                    };

                    StripeCheckout.open({
                        key:         'pk_test_R5G7qNwaZI2JDSTbAtsE7RyP',
                        address:     true,
                        amount:      plan.price.split('$')[0] * 100,
                        currency:    'usd',
                        name:        'Mist.io',
                        description: plan.title + ' Account',
                        panelLabel:  'Checkout',
                        token:       token
                    });
                }
            },

            template: Ember.Handlebars.compile(home_html)
        });
    }
);
