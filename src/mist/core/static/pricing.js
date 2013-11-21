$(document).ready(function() {
    
    /**
     *  Global variables
     */
    var promo = {};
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
        
        clearPricingTable();
        
        if ('title' in promo) {
            updatePricingTable();
        }
    }
    
    
    /**
     *  Bring pricing table
     *  to normal state.
     *  (meaning no discounts)
     */
    function clearPricingTable() {
        
        plans.forEach(function(plan, index) {
            
            console.info(plan);
            
            var planElement = $('.price-box').eq(index);
            
            // Set up HTML
            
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







