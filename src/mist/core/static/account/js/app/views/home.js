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
                if (Mist.current_plan !== 'None') {
                    $('.' + Mist.current_plan).text('Current');
                    $('.' + Mist.current_plan).addClass('ui-disabled');
                    $('.' + Mist.current_plan).parent().addClass('current-plan');
                }
            },

            openUserDialog: function(){
                $("#user-dialog").popup('option', 'positionTo', '#me-btn').popup("open", {transition: 'pop'});
            },

            openPasswordDialog: function(){
                $("#change-password-dialog").popup('option', 'positionTo', '#change-password').popup("open", {transition: 'pop'});
            },

            purchaseBasic: function(){
                var token = function(res){
                    var $input = $('<input type=hidden name=stripeToken />').val(res.id);
                    $('form').append($input).submit();
                };

                StripeCheckout.open({
                    key:         'pk_test_R5G7qNwaZI2JDSTbAtsE7RyP',
                    address:     true,
                    amount:      5000,
                    currency:    'usd',
                    name:        'Mist.io',
                    description: 'Basic Account',
                    panelLabel:  'Checkout',
                    token:       token
                });
            },

            purchaseStartup: function(){
                var token = function(res){
                    var $input = $('<input type=hidden name=stripeToken />').val(res.id);
                    $('form').append($input).submit();
                };

                StripeCheckout.open({
                    key:         'pk_test_R5G7qNwaZI2JDSTbAtsE7RyP',
                    address:     true,
                    amount:      10000,
                    currency:    'usd',
                    name:        'Mist.io',
                    description: 'Startup Account',
                    panelLabel:  'Checkout',
                    token:       token
                });
            },

            purchaseEnterprise: function(){
                var token = function(res){
                    var $input = $('<input type=hidden name=stripeToken />').val(res.id);
                    $('form').append($input).submit();
                };

                StripeCheckout.open({
                    key:         'pk_test_R5G7qNwaZI2JDSTbAtsE7RyP',
                    address:     true,
                    amount:      50000,
                    currency:    'usd',
                    name:        'Mist.io',
                    description: 'Enterprise Account',
                    panelLabel:  'Checkout',
                    token:       token
                });
            },

            template: Ember.Handlebars.compile(home_html)
        });
    }
);
