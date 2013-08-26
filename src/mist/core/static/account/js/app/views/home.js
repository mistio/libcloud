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
            gravatarURL: 'https://www.gravatar.com/avatar/'+md5("blah@blah.org")+'?d=blank&s=40',
            email: "blah@blah.org",
            logout: true,

            didInsertElement: function() {
                $('.Trial').text('Try it!');
                if (Mist.current_plan['title'] !== '') {
                    $('.' + Mist.current_plan['title']).text('Current');
                    $('.' + Mist.current_plan['title']).addClass('ui-disabled');
                    $('.' + Mist.current_plan['title']).parent().addClass('current-plan');
                    if ((Mist.current_plan['title'] == 'Free') && (!(Mist.current_plan['expired']))) {
                        $('#plan-free').show();
                    } else {
                        $('#plan-free').hide();
                    }
                    if ((!Mist.current_plan['title'])) {
                        //got current_plan {}
                        $('#plan-free').show();
                    }                                                
                }                
            },

            openUserDialog: function(){
                $("#user-dialog").popup('option', 'positionTo', '#me-btn').popup("open", {transition: 'pop'});
            },

            openPasswordDialog: function(){
                $("#change-password-dialog").popup('option', 'positionTo', '#change-password').popup("open", {transition: 'pop'});
            },

            saveDetails: function(){
                //TODO: POST details to backend
            },

            getTrial: function(){
                $("#trial-dialog").popup("open", {transition: 'pop'});
            },

            submitTrial: function(){
                //TODO: POST data to backend
                if ($('#trial-user-name').val() && $('#trial-company-name').val()) {
                    var payload = {
                        "action": 'upgrade_plans', 
                        "plan": 'Free',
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
            },

            template: Ember.Handlebars.compile(home_html)
        });
    }
);
