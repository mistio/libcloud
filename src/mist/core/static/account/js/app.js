var startTime = Date.now();

window.App = new Object();

DEBUG_SOCKET = false;
DEBUG_STATS = false;
DEBUG_LOGS = false;


// Define libraries
require.config({
    baseUrl: 'core/account/js/',
    waitSeconds: 200,
    paths: {
        jquery: '/resources/js/lib/jquery-2.1.1.min',
        common: '/resources/js/lib/common',
        text: '/resources/js/lib/require/text',
        ember: '/resources/js/lib/ember-1.6.0.min',
        handlebars: '/resources/js/lib/handlebars-1.3.0.min',
        jqm: '/resources/js/lib/jquery.mobile-1.4.5.min',
        md5: '/resources/js/lib/md5',
    },
    deps: ['jquery', 'common'],
    callback: function () {
        fontTest = $('#font-test')
        handleMobileInit();
        appLoader.init(LOADER_STEPS);
    },
    shim: {
        'ember': {
            deps: ['handlebars', 'md5', 'text', 'jquery']
        }
    }
});


var LOADER_STEPS =  {
    'load ember': {
        before: [],
        exec: function () {
            require(['ember'], function () {
                extendEmberView();
                appLoader.complete('load ember');
            });
        },
    },
    'load files': {
        before: [],
        exec: function () {
            loadFiles(function () {
                appLoader.buffer.files = Array.prototype.slice.call(arguments);
                appLoader.complete('load files');
            });
        }
    },/*
    'load images': {
        before: [],
        exec: function () {
            loadImages(function () {
                appLoader.complete('load images');
            });
        }
    },
    'load socket': {
        before: [],
        exec: function () {
            require(['socket'], function () {
                appLoader.complete('load socket');
            });
        }
    },
    'load multiplex': {
        before: [],
        exec: function () {
            require(['multiplex'], function () {
                appLoader.complete('load multiplex');
            });
        }
    },*/
    'load jqm': {
        before: ['load ember'],
        exec: function () {
            require(['jqm'], function () {
                appLoader.complete('load jqm');
            });
        }
    },
    'load templates': {
        before: ['load ember', 'load files'],
        exec: function () {
            appLoader.buffer.files[0](function () {
                appLoader.complete('load templates');
            });
        }
    },
    'init app': {
        before: ['load templates'],
        exec: function () {
            loadApp.apply(null, [function () {
                Mist.set('ajax', Ajax(CSRF_TOKEN));
                appLoader.complete('init app');
            }].concat(appLoader.buffer.files));
        }
    }/*,
    'init connections': {
        before: ['load socket', 'load ember', 'init app'],
        exec: function () {
            Mist.set('ajax', Ajax(CSRF_TOKEN));
            Mist.set('main', new Socket({
                namespace: 'main',
                onConnect: function (socket) {
                    Mist.set('logs', new Socket({
                        namespace: 'logs'
                    }));
                },
            }));
            if (appLoader)
                appLoader.complete('init connections');
        }
    },
    'fetch first data': {
        before: ['init connections'],
        exec: function () {
            appLoader.complete('fetch first data');
        }
    }*/
};


// Load our app
var loadFiles = function (callback) {
    require([
        'app/templates/templates',
        'app/views/home',
        'app/views/plan',
        'app/views/feedback',
        'app/views/user_menu',
        'app/views/countries',
        'app/views/messagebox',
        'app/controllers/plans',
        'app/controllers/notification',
        'app/controllers/details',
        'app/controllers/subscription'
    ], callback);
};

var loadApp = function(
                    callback,
                    TemplatesBuild,
                    Home,
                    Plan,
                    Feedback,
                    UserMenu,
                    Countries,
                    MessageBox,
                    PlansController,
                    NotificationController,
                    DetailsController,
                    SubscriptionController
                    ) {

    // Hide error boxes on page unload
    window.onbeforeunload = function() {
        $('.ui-loader').hide();
    };

    // Ember Application
    App.ready = callback;
    App = Ember.Application.create(App);
    window.Mist  = App;

    // Globals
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
    App.set('isClientMobile',
        (/iPhone|iPod|iPad|Android|BlackBerry|Windows Phone/)
        .test(navigator.userAgent)
    );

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
