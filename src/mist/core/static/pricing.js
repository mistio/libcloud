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
        
        plans.forEach(function(plan) {
            
            console.info(plan);
            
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
            'decriptionField1': 'Unlimited managed servers',
            'decriptionField2': 'Create, reboot, destroy servers',
            'decriptionField3': 'Filter & tag into groups',
            'decriptionField4': 'Send commands from anywhere'
        };
        
        plans.push(litePlan);
        
        // Construct enterprise plan
        
        var enterprisePlan = {
            'title': 'Enterprise',
            'price': 'call',
            'priceDuration': 'for a quote',
            'decriptionField1': 'Lite +',
            'decriptionField2': 'Monitoring & automation for all of your servers',
            'decriptionField3': 'Unlimited monitoring rules per server',
            'decriptionField4': 'Unrestricted data retention'
        };
        
        plans.push(enterprisePlan);
        
        // Get intermediate plans
        
        $.ajax({
            url: '/plans',
            type: 'GET',
            success: function(data) {
                
                // Construct intermediate plans
                
                data.forEach(function(plan) {
                    
                    var intermediatePlan = {
                        'title': plan.title,
                        'price': '$' + plan.price,
                        'priceDuration': 'per month',
                        'decriptionField1': 'Lite +',
                        'decriptionField2': 'Monitoring & automation for ' + plan.machines_limit + ' servers',
                        'decriptionField3': plan.rules_limit + ' monitoring rules per server',
                        'decriptionField4': plan.data_retention + ' data retention'
                    };
                    
                    plans.push(intermediatePlan);
                });
                
                callback();
            },
            error: function(jqXHR) {
                callback();
            }
        });
    }
    
});







