var startTime = Date.now();

window.App = new Object();

DEBUG_SOCKET = true;
DEBUG_LOGS = false;

// Define libraries
require.config({
    baseUrl: 'core/account/js/',
    waitSeconds: 200,
    paths: {
        jquery: '../../dist/jquery/jquery',
        jqm: '../../dist/jqm/js/jquery.mobile-1.4.5',
        text: '../../dist/requirejs-text/text',
        ember: '../../dist/ember/ember.debug',
        compiler: '../../dist/ember/ember-template-compiler',
        socket: '../../dist/sockjs/sockjs.min',
        md5: '../../dist/md5/build/md5.min',
        common: '../../dist/common',
        multiplex: '../../dist/multiplex',
        init: 'init'
    },
    deps: ['jquery', 'common', 'init'],
    callback: function () {
        fontTest = $('#font-test')
        handleMobileInit();
        appLoader.init(LOADER_STEPS);
    },
    shim: {
        'ember': {
            deps: ['text', 'jquery', 'socket', 'md5', 'compiler']
        }
    }
});

var LOADER_STEPS =  {
    'load ember': {
        before: [],
        exec: function () {
            require(['ember'], function () {
                Ember.ENV._ENABLE_LEGACY_VIEW_SUPPORT = true;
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
        'app/views/messagebox',
        'app/views/session',
        'app/views/token',
        'app/views/dialog',

        'app/controllers/plans',
        'app/controllers/notification',
        'app/controllers/details',
        'app/controllers/subscription',
        'app/controllers/sessions',
        'app/controllers/tokens',
        'app/controllers/feedback',
        'app/controllers/dialog',
        'app/controllers/organization',

        'app/helpers/isEqual',
        'app/helpers/isContained'
    ], callback);
};
