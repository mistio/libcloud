// Define libraries
require.config({
    baseUrl: 'core/account/js/',
    waitSeconds: 200,
    paths: {
        jquery: 'lib/jquery-1.10.2',
        text: 'lib/require/text',
        ember: 'lib/ember-1.1.2',
        handlebars: 'lib/handlebars-1.0.0',
        mobile: 'lib/jquery.mobile-1.4.0-rc.1',
        md5: 'lib/md5',
    },
    shim: {
        'ember': {
            deps: ['handlebars', 'md5', 'text', 'jquery']
        }
    }
});

// Load our app
define( 'app', [
    'jquery',
    'app/views/home',
    'app/views/feedback',
    'app/views/countries',
    'app/views/messagebox',
    'app/controllers/notification',
    'app/controllers/details',
    'app/controllers/subscription',
    'ember'
    ], function($,
                Home,
                Feedback,
                Countries,
                MessageBox,
                NotificationController,
                DetailsController,
                SubscriptionController
                ) {
    function initialize() {

        Ember.LOG_BINDINGS = false;
        $(document).bind("mobileinit", function(){
            $.mobile.ajaxEnabled = false;
            $.mobile.hashListeningEnabled = false;
            $.mobile.linkBindingEnabled = false;
            $.mobile.pushStateEnabled = false;
            $('body').css('overflow', '');
        });

        App = Ember.Application.create({
            rootElement: 'body',
            LOG_TRANSITIONS: false,
            LOG_STATE_TRANSITIONS: false,
            email: null,
            password: null,

            ready: function(){
                Em.run.next(function(){
                    var id = false;
                    for(key in Ember.View.views) {
                        if("application" == Ember.View.views[key].renderedName) {
                            id = key;
                        }
                    }
                    if(id){
                        $("#" + id).attr('data-role', 'page');
                        require(['mobile'], function(){
                            console.log('jqm loaded');
                        });
                    }
                });
            }
        });

        App.set('plans', PLANS);
        App.set('email', EMAIL);
        App.set('firstName', FIRST_NAME);
        App.set('lastName', LAST_NAME);
        App.set('country', COUNTRY);
        App.set('number_of_servers', NUMBER_OF_SERVERS);
        App.set('number_of_people', NUMBER_OF_PEOPLE);
        App.set('company_name', COMPANY_NAME);
        App.set('current_plan', CURRENT_PLAN);
        App.set('user_plans', USER_PLANS);
        App.set('mon_count', MON_COUNT);
        App.set('promo_codes', PROMO_CODES);
        App.set('notificationController', NotificationController.create());
        App.set('detailsController', DetailsController.create());
        App.set('subscriptionController', SubscriptionController.create());
        
        App.Router.map(function() {
            this.route('account');
            this.route('feedback');
        });
        
        App.Checkbox = Ember.Checkbox.extend({
            attributeBindings: [
                'name',
                'id',
                'data-inline'
            ],
        });

        App.TextField = Ember.TextField.extend({
            attributeBindings: [
                'name',
                'data-theme'
            ]
        });
        
        App.HomeView = Home;
        App.FeedbackView = Feedback;
        App.CountriesView = Countries;
        App.MessageBoxView = MessageBox;
        
        /*
         *  PLAN CONFIGURATION FOR BETTER
         *  HANDLEBARS RENDERING (MAINLY)
         *
         */
        
        App.plans.push({
            'expiration': 0,
            'machine_limit': 0,
            'promo_code': 0,
            'price': '$0/month',
            'started': 0,
            'title': 'Free',
            'has_expired': false,
            'isTrial': false,
        });
        
        App.plans.forEach(function(plan) {
            plan.machine_limit = plan.machine_limit.toString();
            if (plan.title == 'Startup') {
                plan.hasTrial = true;
            }
        });
        
        App.plans.reverse();

        if (!App.current_plan.title || App.current_plan.has_expired) {
            App.set('current_plan', App.plans[0]);
        }
        
        // Expose the application globally
        window.Mist = App;
        return App;
    }


    var allImgs = [],
        imgUrls = [],
        thisSheetRules;

    function parseCSS(sheets, urls) {
        var w3cImport = false,
            imported = [],
            importedSrc = [],
            baseURL;
        var sheetIndex = sheets.length;
        while(sheetIndex--){//loop through each stylesheet

            var cssPile = '';//create large string of all css rules in sheet

            if(urls && urls[sheetIndex]){
                baseURL = urls[sheetIndex];
            } else {
                var csshref = (sheets[sheetIndex].href) ? sheets[sheetIndex].href : 'window.location.href';
                var baseURLarr = csshref.split('/');//split href at / to make array
                baseURLarr.pop();//remove file path from baseURL array
                baseURL = baseURLarr.join('/');//create base url for the images in this sheet (css file's dir)
                if (baseURL) {
                    baseURL += '/'; //tack on a / if needed
                }
            }
            if(sheets[sheetIndex].cssRules || sheets[sheetIndex].rules){
                thisSheetRules = (sheets[sheetIndex].cssRules) ? //->>> http://www.quirksmode.org/dom/w3c_css.html
                    sheets[sheetIndex].cssRules : //w3
                    sheets[sheetIndex].rules; //ie
                var ruleIndex = thisSheetRules.length;
                while(ruleIndex--){
                    if(thisSheetRules[ruleIndex].style && thisSheetRules[ruleIndex].style.cssText){
                        var text = thisSheetRules[ruleIndex].style.cssText;
                        if(text.toLowerCase().indexOf('url') != -1){ // only add rules to the string if you can assume, to find an image, speed improvement
                            cssPile += text; // thisSheetRules[ruleIndex].style.cssText instead of thisSheetRules[ruleIndex].cssText is a huge speed improvement
                        }
                    } else if(thisSheetRules[ruleIndex].styleSheet) {
                        imported.push(thisSheetRules[ruleIndex].styleSheet);
                        w3cImport = true;
                    }

                }
            }
            //parse cssPile for image urls
            var tmpImage = cssPile.match(/[^\("]+\.(gif|jpg|jpeg|png)/g);//reg ex to get a string of between a "(" and a ".filename" / '"' for opera-bugfix
            if(tmpImage){
                var i = tmpImage.length;
                while(i--){ // handle baseUrl here for multiple stylesheets in different folders bug
                    var imgSrc = (tmpImage[i].charAt(0) == '/' || tmpImage[i].match('://')) ? // protocol-bug fixed
                        tmpImage[i] :
                        baseURL + tmpImage[i];

                    if(jQuery.inArray(imgSrc, imgUrls) == -1){
                        imgUrls.push(imgSrc);
                    }
                }
            }

            if(!w3cImport && sheets[sheetIndex].imports && sheets[sheetIndex].imports.length) {
                for(var iImport = 0, importLen = sheets[sheetIndex].imports.length; iImport < importLen; iImport++){
                    var iHref = sheets[sheetIndex].imports[iImport].href;
                    iHref = iHref.split('/');
                    iHref.pop();
                    iHref = iHref.join('/');
                    if (iHref) {
                        iHref += '/'; //tack on a / if needed
                    }
                    var iSrc = (iHref.charAt(0) == '/' || iHref.match('://')) ? // protocol-bug fixed
                        iHref :
                        baseURL + iHref;

                    importedSrc.push(iSrc);
                    imported.push(sheets[sheetIndex].imports[iImport]);
                }


            }
        }//loop
        if(imported.length){
            parseCSS(imported, importedSrc);
            return false;
        }
    }

    function preloadImages(callback) {
        var imgs = [];
        parseCSS(document.styleSheets);
        var img;
        var remaining = imgUrls.length;
        for (var i = 0; i < imgUrls.length; i++) {
            img = new Image();
            img.onload = function() {
                --remaining;
                if (remaining <= 0) {
                    callback();
                }
            };
            img.src = imgUrls[i];
            imgs.push(img);
        }
    }

    preloadImages(initialize);
});

//LOGLEVEL comes from home python view and home.pt
function log() {
    try {
        if (LOGLEVEL > 3) {
            return console.log.apply(console, arguments);
        }
    } catch(err) {console.log(err);}
}

function info() {
    try {
        if (LOGLEVEL > 2) {
            return console.info.apply(console, arguments);
        }
    } catch(err) {console.log(err);}
}

function warn() {
    try {
        if (LOGLEVEL > 1) {
            return console.warn.apply(console, arguments);
        }
    } catch(err) {console.log(err);}
}

function error() {
    try {
        if (LOGLEVEL > 0) {
            return console.error.apply(console, arguments);
        }
    } catch(err) {console.log(err);}
}
