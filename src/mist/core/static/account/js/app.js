// Define libraries
var a;
require.config({
    baseUrl: 'core/account/js/',
    waitSeconds: 200,
    paths: {
        jquery: 'lib/jquery-1.10.2',
        text: 'lib/require/text',
        ember: 'lib/ember-1.1.2.min',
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
    'app/views/plan',
    'app/views/feedback',
    'app/views/user_menu',
    'app/views/countries',
    'app/views/messagebox',
    'app/controllers/plans',
    'app/controllers/notification',
    'app/controllers/details',
    'app/controllers/subscription',
    'app/templates/templates',
    'ember'
    ], function($,
                Home,
                Plan,
                Feedback,
                UserMenu,
                Countries,
                MessageBox,
                PlansController,
                NotificationController,
                DetailsController,
                SubscriptionController,
                TemplatesBuild
                ) {

    initialize = function () {

        // JQM init event

        $(document).bind('mobileinit', function() {
            $('#splash').fadeOut(650);
            $.mobile.ajaxEnabled = false;
            $.mobile.pushStateEnabled = false;
            $.mobile.linkBindingEnabled = false;
            $.mobile.hashListeningEnabled = false;
            $.mobile.panel.prototype._bindUpdateLayout = function(){};
            $('body').css('overflow','auto');
        });

        // Hide error boxes on page unload

        window.onbeforeunload = function() {
            $('.ui-loader').hide();
        };

        // Ember Application

        App = Ember.Application.create({
            ready: function() {
                require(['mobile']);
            }
        });

        // Globals

        App.getMonthName = function (date) {
            return ['January','February','March','April','May','June','July',
            'August','September','October','November','December'][date.getMonth()];
        };

        App.decapitalize = function (string) {
            return string.charAt(0).toLowerCase() + string.slice(1);
        };
        
        App.decapitalizeArray = function (array) {
            var newArray = [];
            array.forEach(function(string) {
                newArray.push(App.decapitalize(string));
            });
            return newArray;
        };

        App.splitWords = function (string) {
            if (string.indexOf('-') > -1)
                return string.split('-');
            else if (string.indexOf('_') > -1)
                return string.split('_');
            else if (string.indexOf(' ') > -1)
                return string.split(' ');
            else if (string.match(/([a-z])([A-Z])/g)) {
                var wordJoints = string.match(/([a-z])([A-Z])/g);
                wordJoints.forEach(function(joint) {
                    string = string.replace(joint, joint[0] + '_' + joint[1]);
                });
                return App.splitWords(string);
            }
            return [string];
        };

        App.getViewName = function (view) {
            return view.constructor.toString().split('.')[1].split('View')[0];
        };

        window.Mist = App;

        App.set('ajax', new AJAX(CSRF_TOKEN));

        App.set('plans', PLANS ? PLANS : []);
        App.set('email', EMAIL);
        App.set('firstName', FIRST_NAME);
        App.set('lastName', LAST_NAME);
        App.set('country', COUNTRY);
        App.set('number_of_servers', NUMBER_OF_SERVERS);
        App.set('number_of_people', NUMBER_OF_PEOPLE);
        App.set('company_name', COMPANY_NAME);
        App.set('current_plan', CURRENT_PLAN);
        App.set('plan_records', USER_PLANS ? USER_PLANS : []);
        App.set('mon_count', MON_COUNT);
        App.set('promo_codes', PROMO_CODES);

        CSRF_TOKEN = null;

        // Check if current plan has expired
        if (App.current_plan &&  App.current_plan.has_expired) {
            App.set('current_plan', {
                title: 'Lite'
            });
        }

        // Ember controllers

        App.set('plansController', PlansController.create());
        App.set('detailsController', DetailsController.create());
        App.set('notificationController', NotificationController.create());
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

        App.PlanView = Plan;
        App.HomeView = Home;
        App.UserMenuView = UserMenu;
        App.FeedbackView = Feedback;
        App.CountriesView = Countries;
        App.MessageBoxView = MessageBox;

        return App;
    }


    /**
     *
     *  Ajax wrapper constructor
     *
     */

    function AJAX (csrfToken) {

        this.GET = function(url, data) {
            return this.ajax('GET', url, data);
        };
        this.PUT = function(url, data) {
            return this.ajax('PUT', url, data);
        };
        this.POST = function(url, data) {
            return this.ajax('POST', url, data);
        };
        this.DELETE = function(url, data) {
            return this.ajax('DELETE', url, data);
        };
        this.ajax = function(type, url, data) {

            var ret = {};
            var call = {};

            call.success = function(callback) {
                ret.success = callback;
                return call;
            };
            call.error = function(callback) {
                ret.error = callback;
                return call;
            };
            call.complete = function(callback) {
                ret.complete = callback;
                return call;
            };
            call.ajax = function() {

//                if (type != 'GET') {
//                    if (data) { data.csrf_token = csrfToken; }
//                    else { data = {'csrf_token': csrfToken}; }
//                }

                var ajaxObject = {
                    url: url,
                    type: type,
                    headers: {
                        'Csrf-Token': csrfToken
                    },
                    data: JSON.stringify(data),
                    complete: function(jqXHR) {
                        if (jqXHR.status == 200) {
                            if (ret.success)
                                ret.success(jqXHR.responseJSON);
                        } else if (ret.error) {
                            ret.error(jqXHR.responseText);
                        }
                        if (ret.complete)
                            ret.complete(jqXHR.status == 200, jqXHR.responseJSON);
                    }
                }

                if (Object.keys(data).length === 0) {
                    delete ajaxObject.data;
                }

                $.ajax(ajaxObject);

                return call;
            };
            return call.ajax();
        };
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
