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
        text: 'lib/require/text',
        ember: 'lib/ember-1.6.0.min',
        common: 'lib/common',
        jquery: 'lib/jquery-2.1.1.min',
        jqm: 'lib/jquery.mobile-1.4.5.min',
        handlebars: 'lib/handlebars-1.3.0.min',
        md5: 'lib/md5'
    },
    deps: ['jquery', 'common'],
    callback: function () {
        fontTest = $('#font-test');
        warn('initializing appLoader', appLoader);
        warn(LOADER_STEPS);
        handleMobileInit();
        appLoader.init(LOADER_STEPS);
    },
    shim: {
        'ember': {
            deps: ['handlebars', 'md5', 'text']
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
    },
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
    }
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
    App.set('pass_method', PASS_METHOD);
    App.set('country', COUNTRY);
    App.set('number_of_servers', NUMBER_OF_SERVERS);
    App.set('number_of_people', NUMBER_OF_PEOPLE);
    App.set('company_name', COMPANY_NAME);
    App.set('current_plan', CURRENT_PLAN);
    App.set('plan_records', USER_PLANS ? USER_PLANS : []);
    App.set('mon_count', MON_COUNT);
    App.set('promo_codes', PROMO_CODES);
    App.set('is_ibm_user', IS_IBM_USER);
    App.set('ibm_marketplace_url', IBM_MARKETPLACE_URL);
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
};
