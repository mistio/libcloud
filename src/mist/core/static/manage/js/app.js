// Define libraries
require.config({
    baseUrl: 'core/manage/js/',
    waitSeconds: 200,
    paths: {
        jquery: 'lib/jquery-1.9.1',
        text: 'lib/require/text',
        ember: 'lib/ember-1.0.0-rc.3',
        handlebars: 'lib/handlebars-1.0.0-rc.3',
        mobile: 'lib/jquery.mobile-1.3.0'
    },
    shim: {
        'ember': {
            deps: ['handlebars', 'text', 'jquery']
        }
    }
});

// Load our app
define( 'app', [
    'jquery',
//    'mobile',
    'app/controllers/users',
    'app/controllers/confirmation',
    'app/views/home',
    'app/views/count',
    'app/views/users',
    'app/views/user_list_item',
    'app/views/user',
    'app/views/confirmation_dialog',
    'app/views/user_change_status_dialog',
    'app/views/invitation_dialog',
    'ember'
    ], function($,
//                Mobile,
                UsersController,
                ConfirmationController,
                Home,
                Count,
                Users,
                UserListItem,
                User,
                ConfirmationDialog,
                UserChangeStatusDialog,
                InvitationDialog
                ) {
    function initialize() {
        
        Ember.LOG_BINDINGS = false;
        $(document).on( "mobileinit", function(){
            $.mobile.ajaxEnabled = false;
            $.mobile.hashListeningEnabled = false;
            $.mobile.linkBindingEnabled = false;
            $('#splash').fadeOut(1000);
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
                    

        App.Router.map(function() {
            this.route('users');
            this.route('metrics');
            this.route('user', {
                path : '/users/:user_id'
            });
        });

        App.UserRoute = Ember.Route.extend({
          // Ember.js mindfuck warning
          redirect: function(){
              // redirect if the user visited the URL directly
              if (this.target != undefined){
                  window.location.replace(window.location.href.split('#')[0]+ '#users');
                  window.location.reload();
              }
          },
          model: function(){
              // set redirect target if the user visits directly the URL
              this.target = 'users';
          }          
        });  
        
        App.set('usersController', UsersController.create());
        App.set('confirmationController', ConfirmationController.create());

        App.Select = Ember.Select.extend({
            attributeBindings: [
                'name',
                'data-theme',
                'data-icon',
                'data-native-menu',
                'disabled'
            ],
        });

        App.TextField = Ember.TextField.extend({
            attributeBindings: [
                'name',
                'data-theme'
            ]
        });
        
        App.Checkbox = Ember.Checkbox.extend({
            attributeBindings: [
                'name',
                'id',
                'data-inline'
            ],
        });
        
        App.HomeView = Home;
        App.UserListView = Users;
        App.UserListItemView = UserListItem;

        App.UserView = User;
        App.ConfirmationDialogView = ConfirmationDialog;
        App.UserChangeStatusDialogView = UserChangeStatusDialog;
        App.InvitationDialogView = InvitationDialog;

        App.CountView = Count;

        App.Checkbox = Ember.Checkbox.extend({
            attributeBindings: [
                'name',
                'id',
                'data-inline'
            ],
        });

        // Expose the application globally
        window.Mist = App;
        //App.initialize();
        return App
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
