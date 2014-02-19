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
    /*'app/controllers/users',
    'app/controllers/promos',
    'app/controllers/promo_add',
    'app/controllers/user_search',
    'app/controllers/confirmation',*/
    'app/views/home',
    /*'app/views/user',
    'app/views/users',
    'app/views/promo',
    'app/views/promo_list',
    'app/views/user_search',
    'app/views/user_list_item',
    'app/views/promo_list_item',
    'app/views/invitation_dialog',
    'app/views/confirmation_dialog',
    'app/views/add_promo_code_dialog',
    'app/views/user_change_status_dialog',*/
    'ember'
    ], function($,
                /*UsersController,
                PromosController,
                PromoAddController,
                UserSearchController,
                ConfirmationController,*/
                HomeView
                /*UserView,
                UserListView,
                PromoView,
                PromoListView,
                UserSearchView,
                UserListItemView,
                PromoListItemView,
                InvitationView,
                ConfirmationView,
                PromoAddView,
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


        // Ember views

        App.set('homeView', HomeView);

        return App;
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
