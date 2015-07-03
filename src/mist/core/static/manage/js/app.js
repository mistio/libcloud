var startTime = Date.now();

window.App = new Object();

DEBUG_SOCKET = true;
DEBUG_LOGS = false;

// Define libraries
require.config({
    baseUrl: 'core/manage/js/',
    waitSeconds: 200,
    paths: {
        text: '/resources/js/lib/require/text',
        ember: '/resources/js/lib/ember-1.6.0.min',
        common: '/resources/js/lib/common',
        jquery: '/resources/js/lib/jquery-2.1.1.min',
        jqm: '/resources/js/lib/jquery.mobile-1.4.5.min',
        handlebars: '/resources/js/lib/handlebars-1.3.0.min',
        socket: '/resources/js/lib/sockjs.min',
        multiplex: '/resources/js/lib/multiplex'
    },
    deps: ['jquery', 'common'],
    callback: function () {
        fontTest = $('#font-test')
        handleMobileInit();
        appLoader.init(LOADER_STEPS);
    },
    shim: {
        'ember': {
            deps: ['handlebars', 'text', 'jquery', 'socket']
        }
    }
});


var LOADER_STEPS = {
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
    'load images': {
        before: [],
        exec: function () {
            //loadImages(function () {
                appLoader.complete('load images');
            //});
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
                namespace: 'logs',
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
        'app/routes/logs'

    ], callback);
};


var loadApp = function(
                callback,
                TemplatesBuild,

                UsersController,
                LogsController,
                PromosController,
                PromoCreateController,
                UserSearchController,
                UserActionsController,
                ConfirmationController,
                NotificationController,
                HomeView,
                UserView,
                UserListView,
                PromoView,
                PromoListView,
                PromoCreateView,
                LogListView,
                ConfirmationView,
                UserActionsView,
                UserListItemView,
                PromoListItemView,
                LogListItemView){

    // Hide error boxes on page unload
    window.onbeforeunload = function() {
        $('.ui-loader').hide();
    };

    // Ember Application
    App.ready = callback;
    App = Ember.Application.create(App);
    window.Mist  = App;
    Mist.set('ajax', Ajax(CSRF_TOKEN));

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
        this.route('logs');
        this.route('log', {
            path : '/logs/:log_id',
        });
    });

    // Ember Controllers

    App.set('usersController', UsersController.create());
    App.set('logsController', LogsController.create());
    App.set('promosController', PromosController.create());
    App.set('userSearchController', UserSearchController.create());
    App.set('userActionsController', UserActionsController.create());
    App.set('promoCreateController', PromoCreateController.create());
    App.set('confirmationController', ConfirmationController.create());
    App.set('notificationController', NotificationController.create());

    warn('setting views');
    App.__container__.register('view:home', HomeView , { singleton: true });
    App.__container__.register('view:users', UserListView);
    App.__container__.register('view:user', UserView);
    App.__container__.register('view:promos', PromoListView);
    App.__container__.register('view:promo', PromoView);
    App.__container__.register('view:logs', LogListView);
    App.set('homeView', HomeView);
    App.set('userView', UserView);
    App.set('userListView', UserListView);
    App.set('userListItemView', UserListItemView);
    App.set('userActionsView', UserActionsView);
    App.set('promoView', PromoView);
    App.set('promoListView', PromoListView);
    App.set('promoListItemView', PromoListItemView);
    App.set('promoCreateView', PromoCreateView);
    App.set('logListView', LogListView);
    App.set('logListItemView', LogListItemView);
    App.set('confirmationView', ConfirmationView);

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

    App.getMonthName = function (date) {
        return ['January','February','March','April','May','June','July',
        'August','September','October','November','December'][date.getMonth()];
    };

    App.getSortMonthName = function (date) {
        return ['Jan','Feb','Mar','Apr','May','Jun','Jul',
        'Aug','Sep','Oct','Nov','Dec'][date.getMonth()];
    };

    App.getPromoIdByUrl = function() {
        return window.location.href.split('/')[5];
    };

    App.getUserIdByUrl = function() {
        return window.location.href.split('/')[5];
    };

    App.getViewName = function (view) {
        return view.constructor.toString().split('.')[1].split('View')[0];
    };

    App.capitalize = function (string) {
        return string.charAt(0).toUpperCase() + string.slice(1);
    };

    App.decapitalize = function (string) {
        return string.charAt(0).toLowerCase() + string.slice(1);
    };

    App.capitalizeArray = function (array) {
        var newArray = [];
        array.forEach(function(string) {
            newArray.push(App.capitalize(string));
        });
        return newArray;
    };

    App.decapitalizeArray = function (array) {
        var newArray = [];
        array.forEach(function(string) {
            newArray.push(App.decapitalize(string));
        });
        return newArray;
    };

    App.prettyDate = function(date) {
        var prt_date = new Date(date*1000);
        return App.getMonthName(prt_date) + ' ' + prt_date.getDate() + ', ' + prt_date.getFullYear();
    };

    App.prettyTime = function(date) {

        var showDate = false;
        if (date.getMonth() != new Date().getMonth()) {
            showDate = true;
            var day = date.getUTCDate();
            var month = date.getMonth();
        }

        var hour = date.getHours();
        var min = date.getMinutes();
        var sec = date.getSeconds();
        return (showDate ? day + '/' + month + ' ': '') +
            (hour < 10 ? '0' : '') + hour + ':' +
            (min < 10 ? '0' : '') + min + ':' +
            (sec < 10 ? '0' : '') + sec;
    };

    App.prettyDateTime = function(date) {
        date = parseInt(date);
        var prt_date = new Date(date*1000);
        var hour = prt_date.getHours();
        var min = prt_date.getMinutes();
        var sec = prt_date.getSeconds();
        return App.getMonthName(prt_date) + ' ' + prt_date.getDate() + ', ' + prt_date.getFullYear() + ", " + (hour < 10 ? '0' : '') + hour + ':' + (min < 10 ? '0' : '') + min + ':' + (sec < 10 ? '0' : '') + sec;
    };

    App.dateFromNow = function (date) {

        // Convert timestamps to date
        if (!(date instanceof Date))
            date = new Date(parseInt(date) * 1000);

        var now = new Date();
        var diff = now - date;
        var ret = '';

        if (diff < 10 * TIME_MAP.SECOND)
            ret = 'Now';

        else if (diff < TIME_MAP.MINUTE)
            ret = parseInt(diff / TIME_MAP.SECOND) + ' sec';

        else if (diff < TIME_MAP.HOUR)
            ret = parseInt(diff / TIME_MAP.MINUTE) + ' min';

        else if (diff < TIME_MAP.DAY)
            ret = parseInt(diff / TIME_MAP.HOUR) + ' hour';

        else if (diff < 2 * TIME_MAP.DAY)
            ret = 'Yesterday';

        else if (diff < TIME_MAP.YEAR)
            ret = Mist.getSortMonthName(date) + ' ' + date.getUTCDate();


        if (ret.indexOf('sec') > -1 ||
            ret.indexOf('min') > -1 ||
            ret.indexOf('hour') > -1) {

            // Add 's' for plural
            if (ret.split(' ')[0] != '1')
                ret = ret + 's';

            ret = ret + ' ago';
        }

        return ret;
    };

    App.isScrolledToBottom = function(){
        var distanceToTop = $(document).height() - $(window).height()
        var top = $(document).scrollTop();
        return distanceToTop - top < 20;
    };

    App.isScrolledToTop = function () {
        return window.pageYOffset <= 20;
    };

    App.switchElementVisibility = function(elementSelector) {
        var element = $('#' + elementSelector);
        if (element.css('display') == 'none')
            element.slideDown();
        else
            element.slideUp();
    };

    App.arrayToListString = function(array, attribute) {
        var listString = '';
        array.forEach(function(item, index) {
            listString += item[attribute];
            if (index < array.length - 1)
                listString += ', ';
        });
        return listString;
    };

    App.isValidDate = function(string) {
          var bits = s.split('/');
          var d = new Date(bits[2], bits[1] - 1, bits[0]);
          return d && (d.getMonth() + 1) == bits[1] && d.getDate() == Number(bits[0]);
    };

    App.splitWords = function (string) {
        if (string.indexOf('-') > -1)
            return string.split('-');
        else if (string.indexOf('_') > -1)
            return string.split('_');
        else if (string.indexOf(' ') > -1)
            return string.split(' ');
        else if (string.match(/([a-z])([A-Z])/g)) {
            var wordJoints = string.match(/([a-z])([A-Z])/g);
            wordJoints.forEach(function(joint) {
                string = string.replace(joint, joint[0] + '_' + joint[1]);
            });
            return App.splitWords(string);
        }
        return [string];
    };
}


var loadImages = function (callback) {
    // Spritesheet's name includes a timestamp each
    // time we generate it. So we use this "hack" to
    // get it's path and preload it
    var dummy = $('<div class="user"></div>').appendTo('body');
    var url = dummy.css('background-image')
    .split("(")[1] // remove "url()" wrapper
    .split(")")[0]
    .replace(/\"/g, ""); // remove extra quotes
    dummy.remove();
    // Hardcode images not on the spritesheet
    var images = [
        url,
        'resources/images/ajax-loader.gif',
        'resources/images/spinner.gif',
    ];
    var remaining = images.length;

    // Load 'em!
    for (var i = 0; i < images.length; i++) {
        var img = new Image();
        img.onload = onImageLoad;
        img.src = images[i];
    }

    function onImageLoad () {
        if (--remaining == 0)
            callback();
    }
};


var setupChannelEvents = function (socket, namespace, callback) {
    if (namespace == 'main')
        return setupMainChannel(socket, callback);
    else if (namespace == 'logs')
        return setupLogChannel(socket, callback);
    else return callback();
};


var setupLogChannel = function (socket, callback) {
    Mist.setProperties({
        openIncidents: new Array(),
        openSessions: new Array(),
        openShells: new Array()
    });

    socket.on('open_incidents', function (openIncidents) {
        require(['app/models/story'], function (StoryModel) {
            var models = openIncidents.map(function (incident) {
                return StoryModel.create(incident);
            });
            Mist.set('openIncidents', models);
        });
    }).on('open_sessions', function (sessions) {
        Mist.set('openSessions', sessions);
    }).on('open_shells', function (shells) {
        Mist.set('openShells', shells);
    }).emit('ready');
    if (callback)
        callback();
};


var setupMainChannel = function(socket, callback) {
    socket.on('list_users', function (users) {
        Mist.usersController.load(users);
    }).emit('ready');
};
