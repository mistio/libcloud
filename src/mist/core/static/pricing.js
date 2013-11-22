$(document).ready(function() {
    
    initialize();
        
    /**
     *  Starting point.
     *  Sets up pricing table,
     *  chekcs for promo code 
     *  and shows the blog
     */
    function initialize() {
        
        getAvailablePlans(continueInit);
        
        function continueInit(plans) {
            console.info(plans);
            fillPricingTable(plans);
            showPricingTableOffers(getPromoCode(), plans);
            
            $('#tumblr-content').html('<script type="text/javascript" src="/core/tumblrBadge-1.1.js"></script>');
        }
    }
    
    
    /**
     *  Fill pricing table
     *  with available plans
     */
    function fillPricingTable(plans) {
        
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
    function showPricingTableOffers(promo, plans) {
        
        if (!promo) 
            return;
        
        // Find the plans on which promo
        // code gives discount
        
        plans.forEach(function(plan, index) {
            promo.plans.forEach(function(promo_plan) {
                if (plan.title == promo_plan) {
                    
                    var planElement = $('.price-box').eq(index);
                    
                    // Calculate new data
                    
                    var price = plan.price.substring(plan.price.lastIndexOf('$') + 1, plan.price.length);
                    var newPrice = Math.round(price * (1 - (promo.discount/100)));
                    var strikedPriceHTML = '<strike>' + plan.price + '</strike>';
                    var newDuration = 'for ' + promo.duration + ' days';
                    
                    // Update table
                    
                    $(planElement).find('.s_price').html(strikedPriceHTML);
                    $(planElement).find('.s_new_price').text('$' + newPrice);
                    $(planElement).find('.s_month').text(newDuration);
                    
                }
            });
        });
        
        normalizePricingTalbe(promo, plans);
    }
    
    
    /**
     *  Used to create a dummy
     *  new price to plans that
     *  don't have a promo discount.
     *  This way the pricing table 
     *  look decent.
     */
    function normalizePricingTalbe(promo, plans) {
        
        if (!promo) return;
        
        var planHasPromo;
        plans.forEach(function(plan, index) {
            planHasPromo = false;
            promo.plans.some(function(promo_plan) {
                if (plan.title == promo_plan) {
                    return planHasPromo = true;
                }
            });
            if (!planHasPromo) {
                var planElement = $('.price-box').eq(index);
                $(planElement).addClass('no_discount').find('.s_new_price').text('.');
            }
        });
    }


    /**
     *  Push all available
     *  plans to "plans"
     *  global variable
     */
    function getAvailablePlans(callback) {
        
        var plans = [];
        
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
            'priceDuration': 'for a quote +1-650-666-9298',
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
                
                callback(plans);
            },
            error: function(jqXHR) {
                callback([]);
            }
        });
    }

    /**
     *  Check if there is a promo
     *  code in sessionStorage and
     *  parse it to "promo" global
     *  variable
     */
    function getPromoCode() {
        return JSON.parse(sessionStorage.getItem('promo'));
    }

});







