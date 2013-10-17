location.hash = '#splash';

// Define libraries
require.config({
    baseUrl: 'core/manage/js/',
    paths: {
        jquery: 'lib/jquery-1.8.3',
        text: 'lib/require/text',
        ember: 'lib/ember-1.0.0-pre.2',
        mobile: 'lib/jquery.mobile-1.2.0',
        handlebars: 'lib/handlebars-1.0.rc.1'
        },
    shim: {
        'ember': {
            deps: ['text', 'handlebars','jquery', 'mobile']
        },
        'mobile': {
            deps: ['jquery' ]
        }
    }
});

// Load our app
define( 'app', [
    'jquery',
    'mobile',
    'app/controllers/users',
    'app/controllers/user_search',
    'app/controllers/confirmation',
    'app/controllers/promos',
    'app/views/home',
    'app/views/count',
    'app/views/users',
    'app/views/user_list_item',
    'app/views/user',
    'app/views/user_search',
    'app/views/confirmation_dialog',
    'app/views/user_change_status_dialog',
    'app/views/invitation_dialog',
    'app/views/promos',
    'app/views/promo',
    'app/views/promo_list_item',
    'app/views/add_promo_code_dialog',
    'ember'
    ], function($,
                Mobile,
                UsersController,
                UserSearchController,
                ConfirmationController,
                PromosController,
                Home,
                Count,
                Users,
                UserList,
                User,
                UserSearch,
                ConfirmationDialog,
                UserChangeStatusDialog,
                InvitationDialog,
                Promos,
                Promo,
                PromoListItem,
                AddPromoCodeDialog
                ) {

        // Prevent double rendering of views
        var mobileinit = false;

        $(document).bind('pageinit', function() {
            if (mobileinit){
                return;
            }
            mobileinit = true;
            var App = Ember.Application.create({
                // Constructor
                init: function() {
                    this._super();

                    this.set(
                        'usersController',
                        UsersController.create()
                    );
                    
                    this.set(
                        'userSearchController',
                        UserSearchController.create()
                    );

                    this.set(
                        'confirmationController',
                        ConfirmationController.create()
                    );

                    this.set(
                        'promosController',
                        PromosController.create()
                    );

                    setTimeout(function(){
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

            App.PromosView = Promos;
            var promosView = Promos.create();
            promosView.append();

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
	            /*var distanceToViewportTop = (
	                $(document).height() - $(window).height());
	            var viewPortTop = $(document).scrollTop();
	        
	            if (viewPortTop === 0) {
	                // if we are at the top of the page, don't do
	                // the infinite scroll thing
	                return false;
	            }
	            return (viewPortTop - distanceToViewportTop === 0);*/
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
    }
);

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
