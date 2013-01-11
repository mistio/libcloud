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
    'app/views/home',
    'app/views/count',
    'app/views/users',
    'app/views/user_list_item',
    'app/views/user',
    'ember'
    ], function($,
                Mobile,
                UsersController,
                Home,
                Count,
                Users,
                UserList,
                User
                ) {

        // Prevent double rendering of views
        var mobileinit = false;

        $(document).bind('pageinit', function() {
            if (mobileinit){
                return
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
                    setTimeout(function(){warn('change');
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
            App.initialize();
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
