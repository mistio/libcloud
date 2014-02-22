$(document).ready(function() {

    initialize();


    /**
     *  Main-like function
     */
    function initialize() {

        // Available plans are being loaded 
        // through an ajax call. So, we need
        // to apply a callback logic to
        // continue initializng the page 
        // after plans have loaded

        getAvailablePlans(continueInit);

        function continueInit(plans) {

            displayPricingTable(plans);
            displayOffers(plans, getPromoCode());
            displayBlog();
            handleButtons();
        }
    }


    /**
     *  Dynamically fill pricing
     *  information to html tables
     *  and then make it visible
     */
    function displayPricingTable(plans) {

        if (!plans) return;

        plans.forEach(function(plan, index) {

            var planElement = $('.price-grid').eq(index);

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
            
            // store plan title to "Get it" button
            $(planElement).find('a').attr('data-plan', plan.title);
        });

        // Show up all pricing tables
        setTimeout(function() {
            $('#pricing .price-grid').show();
        }, 10);
    }


    /**
     *  Extract discounts from
     *  promo object and display
     *  them on the pricing table
     */
    function displayOffers(plans, promo) {

        if (!promo || !plans) return;

        // Find the plans for which promo
        // code gives discount
        plans.forEach(function(plan, index) {
            promo.plans.forEach(function(promo_plan) {
                if (plan.title == promo_plan) {

                    var planElement = $('.price-box').eq(index);

                    // Calculate new data
                    var price = plan.price.substring(plan.price.lastIndexOf('$') + 1, plan.price.length);
                    var newPrice = Math.round(price * (1 - (promo.discount/100)));
                    var strikedPriceHTML = '<strike class="old-price">' + plan.price + ' /month</strike>';
                    var newDuration = 'for ' + promo.duration + ' days';

                    // Update table
                    $(planElement).find('.s_price').html(strikedPriceHTML);
                    $(planElement).find('.s_new_price').text('$' + newPrice + ' /month');
                    $(planElement).find('.s_month').text(newDuration);
                }
            });
        });

        normalizePricingTalbe(plans, promo);
    }


    /**
     *  When discount prices are
     *  displayed, pricing table
     *  becomes uneven. This
     *  function uses css tricks
     *  to bring it back to normal
     */
    function normalizePricingTalbe(plans, promo) {

       if (!promo || !plans) return;

        var planHasPromo = false;
        plans.forEach(function(plan, index) {

            // Find plans that don't have promo discount
            planHasPromo = false;
            promo.plans.some(function(promo_plan) {
                if (plan.title == promo_plan)
                    return planHasPromo = true;
            });

            // Normalize plan table
            if (!planHasPromo) {
                $('.price-box').eq(index).addClass('no_discount').find('.s_new_price').text('.');
            }
        });
    }


    /**
     *  Create an object that
     *  contains all pricing
     *  related information 
     *  about each plan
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

                plans.push(enterprisePlan);

                // Construct intermediate plans
                data.forEach(function(plan) {
                    plans.push({
                        'title': plan.title,
                        'price': '$' + plan.price,
                        'priceDuration': 'per month',
                        'descriptionField1': 'Lite +',
                        'descriptionField2': 'Monitoring & automation for ' + plan.machines_limit + ' servers',
                        'descriptionField3': plan.rules_limit + ' monitoring rules per server',
                        'descriptionField4': plan.data_retention + ' ' + plan.data_retention_unit + ' data retention'
                    });
                });

                plans.push(litePlan);
                plans.reverse();

                callback(plans);
            },
            error: function(jqXHR) {
                callback([]);
            }
        });
    }


    /**
     *  Checks if there is a promo
     *  code in sessionStorage and
     *  return it
     */
    function getPromoCode() {
        return JSON.parse(sessionStorage.getItem('promo'));
    }


    /**
     *  Inject code to display
     *  blog on the bottom of
     *  the page,
     */
    function displayBlog() {
        $('#tumblr-content').html('<script type="text/javascript" src="/core/tumblrBadge-1.1.js"></script>');
    }


    /**
     *  Handles "Get it" and
     *  "Get free trial" buttons
     */
    function handleButtons() {

        $('.price-grid a, #trial-bundle a').click(function(event) {
            
            var plan = $(event.target).attr('data-plan');   // Get plan title
            sessionStorage.setItem('selectedPlan', plan);  // Store it to session
            _gaq.push(['_trackEvent', 'Singup', plan]);     // Send decision to google analytics
            $('#signup').popup('open');          // Click the top signup button
        });
    }
});
