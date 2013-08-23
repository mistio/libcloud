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
                if (Mist.current_plan !== '') {
                    $('.' + Mist.current_plan).text('Current');
                    $('.' + Mist.current_plan).addClass('ui-disabled');
                    $('.' + Mist.current_plan).parent().addClass('current-plan');
                }
            },

            openUserDialog: function(){
                $("#user-dialog").popup('option', 'positionTo', '#me-btn').popup("open", {transition: 'pop'});
            },

            openPurchaseDialog: function(plan){
                $("#purchase-dialog").popup("open", {transition: 'pop'});
                $("#purchase-dialog h1").text(plan.title + ' Plan');
                $("#plan-cost").text(plan.price);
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
                    $('#trial-user-name').val('');
                    $('#trial-company-name').val('');
                    $("#trial-dialog").popup("close");
                } else {
                    if (!($('#trial-user-name').val())) {
                        $('#trial-user-name').focus();
                    } else {
                        $('#trial-company-name').focus();
                    }
                }
            },

            submitPurchase: function(){
                //TODO: POST data to backend
                if ($('#card-number').val() && $('#expiration-date').val() && $('#name-on-card').val() && $('#cvc').val()) {
                    var payload = {
                        'action': 'upgrade_plans',
                        'plan': $('#purchase-dialog h1').text().split(' ')[0],
                    }

                    $.ajax({
                    url: '/account',
                    type: "POST",
                    contentType: "application/json",
                    dataType: "json",
                    headers: { "cache-control": "no-cache" },
                    data: JSON.stringify(payload),
                    success: function(result) {
                        console.log('Succesfully bought plan')
                        $('#card-number').val('');
                        $('#expiration-date').val('');
                        $('#name-on-card').val('');
                        $('#cvc').val('');
                        $("#purchase-dialog").popup("close");
                    },
                    error: function(request){
                        //TODO: Display error
                    }
                });
                } else {
                    if (!($('#card-number').val())) {
                        $('#card-number').focus();
                    } else if (!($('#expiration-date').val())){
                        $('#expiration-date').focus();
                    } else if (!($('#name-on-card').val())){
                        $('#name-on-card').focus();
                    } else if (!($('#cvc').val())){
                        $('#cvc').focus();
                    }
                }
            },

            purchase: function(plan){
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
