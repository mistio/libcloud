// Define libraries
require.config({
    baseUrl: 'core/manage/js/',
    waitSeconds: 200,
    paths: {
        text: 'lib/require/text',
        ember: 'lib/ember-1.4.1',
        jquery: 'lib/jquery-2.1.0',
        mobile: 'lib/jquery.mobile-1.4.1',
        handlebars: 'lib/handlebars-1.3.0',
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
    'app/controllers/users',
    'app/controllers/promos',
    'app/controllers/promo_create',
    'app/controllers/user_search',
    'app/controllers/confirmation',
    'app/controllers/notification',
    'app/views/home',
    //'app/views/user',
    'app/views/user_list',
    'app/views/promo',
    'app/views/promo_list',
    //'app/views/user_search',
    'app/views/promo_create',
    'app/views/confirmation',
    'app/views/user_list_item',
    'app/views/promo_list_item',
    /*'app/views/invitation_dialog',
    'app/views/user_change_status_dialog',*/
    'ember'
    ], function($,
                UsersController,
                PromosController,
                PromoCreateController,
                UserSearchController,
                ConfirmationController,
                NotificationController,
                HomeView,
                //UserView,
                UserListView,
                PromoView,
                PromoListView,
                //UserSearchView,
                PromoCreateView,
                ConfirmationView,
                UserListItemView,
                PromoListItemView
                /*InvitationView,
                ConfirmationView,
                UserStatusView*/
                ) {

    function initialize() {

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

        window.Mist = App;
        App.set('ajax', new AJAX());
        App.set('baseUrl', window.location.href.split('/manage')[0]);


        // Ember routes and routers

        App.Router.map(function() {
            this.route('users');
            this.route('user', {
                path : '/users/:user_id',
            });
            this.route('promos');
            this.route('promo', {
                path : '/promos/:promo_id',
            });
        });

        App.PromosRoute = Ember.Route.extend({
            activate: function() {
                Ember.run.next(function() {
                    document.title = 'mist.io - promos';
                });
            },
            exit: function() {
                Mist.promosController.content.forEach(function(promo){
                     promo.set('selected', false);
                });
            }
        });

        App.PromoRoute = Ember.Route.extend({
            activate: function() {
                Ember.run.next(function() {
                    document.title = 'mist.io - ' + Mist.getPromoIdByUrl();
                });
            },
            redirect: function() {
                Mist.promosController.set('promoRequest', Mist.getPromoIdByUrl());
            },
            model: function() {
                if (Mist.promosController.loading) {
                    return {title: ''};
                }
                return Mist.promosController.getPromo(Mist.getPromoIdByUrl());
            }
        });


        // Ember views

        App.set('homeView', HomeView);
        App.set('promoView', PromoView);
        App.set('userListView', UserListView);
        App.set('promoListView', PromoListView);
        App.set('promoCreateView', PromoCreateView);
        App.set('confirmationView', ConfirmationView);
        App.set('userListItemView', UserListItemView);
        App.set('promoListItemView', PromoListItemView);


        // Ember Controllers

        App.set('usersController', UsersController.create());
        App.set('promosController', PromosController.create());
        App.set('userSearchController', UserSearchController.create());
        App.set('promoCreateController', PromoCreateController.create());
        App.set('confirmationController', ConfirmationController.create());
        App.set('notificationController', NotificationController.create());


        // Ember custom widgets

        App.Checkbox = Ember.Checkbox.extend({
            attributeBindings: [
                'data-mini'
            ],
        });

        App.TextField = Ember.TextField.extend({
            autocapitalize: 'off',
            attributeBindings: [
                'data-theme',
                'autocapitalize'
            ],
        });


        // Mist functions

        App.getPromoIdByUrl = function() {
            return window.location.href.split('/')[5];
        }

        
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

                if (type != 'GET') {
                    if (data) { data.csrf_token = csrfToken; }
                    else { data = {'csrf_token': csrfToken}; }
                }

                var ajaxObject = {
                    url: url,
                    type: type,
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
    /*
        // Prevent double rendering of views
        var mobileinit = false;

        $(document).bind('pageinit', function() {
            if (mobileinit) {
                return;
            }
            mobileinit = true;
            var App = Ember.Application.create({
                init: function() {
                    this.set('usersController', UsersController.create());
                    this.set('userSearchController', UserSearchController.create());
                    this.set('confirmationController', ConfirmationController.create());
                    this.set('promosController', PromosController.create());
                    this.set('promoAddController', PromoAddController.create());
                    
                    Ember.run.later(function() {
                        $.mobile.changePage('#home', { transition: 'fade' });
                    }, 2000);
                }
            });

            App.HomeView = Home;
            var homeView = Home.create();
            homeView.append();

            App.UsersView = Users;
            var usersView = Users.create();
            usersView.append();

            App.UserListView = UserList;

            App.UserView = User;
            var userView = User.create();
            userView.append();
            
            App.UserSearchView = UserSearch;

            App.PromoListView = PromoList;
            var promoListView = PromoList.create();
            promoListView.append();

            App.PromoListItemView = PromoListItem;

            App.PromoView = Promo;
            var promoView = Promo.create();
            promoView.append();

            App.ConfirmationDialogView = ConfirmationDialog;
            var confirmationDialogView = ConfirmationDialog.create();
            confirmationDialogView.append();

            App.UserChangeStatusDialogView = UserChangeStatusDialog;
            var userChangeStatusDialogView = UserChangeStatusDialog.create();
            userChangeStatusDialogView.append();

            App.AddPromoCodeDialogView = AddPromoCodeDialog;
            var addPromoCodeDialogView = AddPromoCodeDialog.create();
            addPromoCodeDialogView.append();

            App.InvitationDialogView = InvitationDialog;
            var invitationDialogView = InvitationDialog.create();
            invitationDialogView.append();

            App.CountView = Count;

            App.Checkbox = Ember.Checkbox.extend({
                attributeBindings: [
                    'name',
                    'id',
                    'data-inline'
                ],
            });
            
        	App.isScrolledToBottom = function(){
	            var distanceToTop = $(document).height() - $(window).height(),
       			top = $(document).scrollTop();
       			
       			return top === distanceToTop;
        	};

            App.TextField = Ember.TextField.extend({
                attributeBindings: [
                    'name',
                    'data-theme'
                ]
            });
            
            App.set('renderedUsers', Ember.ArrayController.create());

            // Expose the application globally
            window.Mist = App;
            App.initialize();
            return App;
        });
        */
    initialize();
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
