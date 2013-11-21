$(document).ready(function() {
    
    /**
     *  Global variables
     */
    var promo = window.name; // Promo code title is set to this variable from splash.js
    var plans = [];
    
    
    // Call getAvailablePlans() to update the plans object
    // and have it call the initialize() method when finished
    getAvailablePlans(initialize);
    
        
    /**
     *  Starting point.
     *  Checks if there is
     *  an available promo
     *  and such...
     */
    function initialize() {

        //Blog module did not show blog posts, so we added this line
        $('#tumblr-content').html('<script type="text/javascript" src="/core/tumblrBadge-1.1.js"></script>');

        clearPricingTable();
        
        if (promo) {
            $.ajax({
                type: 'GET',
                url: '/promo_codes/' + promo,
                headers: { 'cache-control': 'no-cache' },
                success: function(data) {
                    console.info(data);
                    promo = data;
                    updatePricingTable();
                }
            });
        }
        
    }
    
    
    /**
     *  Bring pricing table
     *  to normal state.
     *  (meaning no discounts)
     */
    function clearPricingTable() {
        
        plans.forEach(function(plan, index) {
            
            var planElement = $('.price-box').eq(index);
            
            $(planElement).find('.s_service').text(plan.title);
            $(planElement).find('.s_price').text(plan.price);
            $(planElement).find('.s_month').text(plan.priceDuration);
            
            if (index > 0) { // plan is not Lite
                $(planElement).find('.description-field-1 div').text(plan.descriptionField1);
            } else {
                $(planElement).find('.description-field-1').text(plan.descriptionField1);
            }
            
            $(planElement).find('.description-field-2').text(plan.descriptionField2);
            $(planElement).find('.description-field-3').text(plan.descriptionField3);
            $(planElement).find('.description-field-4').text(plan.descriptionField4);
        });
        
    }
    
    
    /**
     *  Show available discounts
     *  on the pricing table
     */
    function updatePricingTable() {
        
        // Find the plans on which promo
        // code gives discount
        
        plans.forEach(function(plan, index) {
            promo.plans.forEach(function(promo_plan) {
                if (plan.title == promo_plan) {
                    
                    var planElement = $('.price-box').eq(index);
                    
                    // Calculate new data
                    
                    var price = plan.price.substring(plan.price.lastIndexOf('$') + 1, plan.price.length);
                    var newPrice = Math.round(price * (1 - (promo.discount/100)));
                    var newHTML = '<strike>' + plan.price + '</strike> $' + newPrice;
                    var newDuration = 'for ' + promo.duration + ' days';
                    
                    // Update table
                    
                    $(planElement).find('.s_price').html(newHTML);
                    $(planElement).find('.s_month').text(newDuration);
                    
                }
            });
        });
    }


    /**
     *  Returns an object that
     *  contains all of the
     *  available plans
     */
    function getAvailablePlans(callback) {
        
        // Construct lite plan
        
        var litePlan = {
            'title': 'Lite',
            'price': 'free',
            'priceDuration': 'forever',
            'descriptionField1': 'Unlimited managed servers',
            'descriptionField2': 'Create, reboot, destroy servers',
            'descriptionField3': 'Filter & tag into groups',
            'descriptionField4': 'Send commands from anywhere'
        };
        
        // Construct enterprise plan
        
        var enterprisePlan = {
            'title': 'Enterprise',
            'price': 'call',
            'priceDuration': 'for a quote',
            'descriptionField1': 'Lite +',
            'descriptionField2': 'Monitoring & automation for all of your servers',
            'descriptionField3': 'Unlimited monitoring rules per server',
            'descriptionField4': 'Unrestricted data retention'
        };
        
        // Get intermediate plans
        
        $.ajax({
            url: '/plans',
            type: 'GET',
            success: function(data) {
                
                plans.push(litePlan);
                
                // Construct intermediate plans
                
                data.forEach(function(plan) {
                    
                    var intermediatePlan = {
                        'title': plan.title,
                        'price': '$' + plan.price,
                        'priceDuration': 'per month',
                        'descriptionField1': 'Lite +',
                        'descriptionField2': 'Monitoring & automation for ' + plan.machines_limit + ' servers',
                        'descriptionField3': plan.rules_limit + ' monitoring rules per server',
                        'descriptionField4': plan.data_retention + ' ' + plan.data_retention_unit + ' data retention'
                    };
                    
                    plans.push(intermediatePlan);
                });
                
                plans.push(enterprisePlan);
                
                callback();
            },
            error: function(jqXHR) {
                callback();
            }
        });
    }

});







