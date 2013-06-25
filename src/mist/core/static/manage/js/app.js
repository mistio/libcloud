//location.hash = '#splash';

// Define libraries
require.config({
    baseUrl: 'core/manage/js/',
    paths: {
        jquery: 'lib/jquery-1.9.1',
        text: 'lib/require/text',
        ember: 'lib/ember-1.0.0-rc.5',
        mobile: 'lib/jquery.mobile-1.3.0',
        handlebars: 'lib/handlebars-1.0.0-rc.4'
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
                Mobile,
                UsersController,
                ConfirmationController,
                Home,
                Count,
                Users,
                UserList,
                User,
                ConfirmationDialog,
                UserChangeStatusDialog,
                InvitationDialog
                ) {

        // Prevent double rendering of views
        var mobileinit = false;

        $(document).bind('pageinit', function() {
            if (mobileinit){
                return
            }
            mobileinit = true;
            var App = Ember.Application.create({
                rootElement: 'body',
            LOG_TRANSITIONS: true,
            LOG_STATE_TRANSITIONS: true,
                // Constructor
                ready: function(){
                    Em.run.next(function(){
                        $.mobile.ajaxEnabled = false;
                        $.mobile.hashListeningEnabled = false;
                        $.mobile.linkBindingEnabled = false;
                        $('#splash').fadeOut(1000);
                        $('body').css('overflow', '');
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

            App.set('usersController', UsersController.create());
            App.set('confirmationController', ConfirmationController.create());


            App.HomeView = Home;
            App.UsersView = Users;
            App.UserListView = UserList;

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
