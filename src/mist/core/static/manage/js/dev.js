var startTime = Date.now();

window.App = new Object();

DEBUG_SOCKET = true;
DEBUG_LOGS = false;

// Define libraries
require.config({
    baseUrl: 'core/manage/js/',
    waitSeconds: 200,
    paths: {
        jquery: '../../dist/jquery/jquery',
        jqm: '../../dist/jqm/js/jquery.mobile-1.4.5',
        text: '../../dist/requirejs-text/text',
        ember: '../../dist/ember/ember.debug',
        compiler: '../../dist/ember/ember-template-compiler',
        socket: '../../dist/sockjs/sockjs.min',
        common: '../../dist/common',
        multiplex: '../../dist/multiplex',
        init: 'init'
    },
    deps: ['jquery', 'common', 'init', 'ember'],
    callback: function () {
        fontTest = $('#font-test')
        handleMobileInit();
        appLoader.init(LOADER_STEPS);
    },
    shim: {
        'ember': {
            deps: ['jquery', 'compiler']
        }
    }
});


var LOADER_STEPS = {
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
                appLoader.complete('init app');
            }].concat(appLoader.buffer.files));
        }
    },
    'init connections': {
        before: ['load socket', 'load ember', 'init app'],
        exec: function () {
            Mist.set('logs', new Socket({
                namespace: 'manage_logs',
                onConnect: function (socket) {
                    warn('connected log socket');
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
    }
};


var loadFiles = function (callback) {
    require([
        'app/templates/templates',

        'app/controllers/users',
        'app/controllers/logs',
        'app/controllers/promos',
        'app/controllers/promo_create',
        'app/controllers/user_search',
        'app/controllers/user_actions',
        'app/controllers/confirmation',
        'app/controllers/notification',

        'app/views/home',
        'app/views/user',
        'app/views/user_list',
        'app/views/promo',
        'app/views/promo_list',
        'app/views/promo_create',
        'app/views/log_list',
        'app/views/confirmation',
        'app/views/user_actions',
        'app/views/user_list_item',
        'app/views/promo_list_item',
        'app/views/log_list_item',

        'app/routes/index',
        'app/routes/users',
        'app/routes/user',
        'app/routes/promos',
        'app/routes/promo',
        'app/routes/logs',

        'app/helpers/isEqual'
    ], callback);
};
