// Define libraries
require.config({
    baseUrl: 'core/manage/js/',
    waitSeconds: 200,
    paths: {
        text: 'lib/require/text',
        ember: 'lib/ember-1.4.1.min',
        jquery: 'lib/jquery-2.1.0.min',
        mobile: 'lib/jquery.mobile-1.4.2.min',
        handlebars: 'lib/handlebars-1.3.0.min',
        socket: 'lib/socket.io',
    },
    shim: {
        'ember': {
            deps: ['handlebars', 'text', 'jquery', 'socket']
        }
    }
});

// Load our app
define( 'app', [
    'jquery',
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
    'app/templates/templates',
    'ember',
    ], function($,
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
                LogListItemView,
                TemplatesBuild
                ) {

    initialize = function () {

        // JQM init event

        $(document).bind('mobileinit', function() {
            $('#splash').fadeOut(650);
            $.mobile.ajaxEnabled = false;
            $.mobile.pushStateEnabled = false;
            $.mobile.linkBindingEnabled = false;
            $.mobile.hashListeningEnabled = false;
            $.mobile.ignoreContentEnabled = true;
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
        App.set('ajax', new AJAX(CSRF_TOKEN));
        App.set('debugSocket', false);
        App.set('socket', Socket({
            namespace: '/mist',
        }));
        App.set('baseUrl', window.location.href.split('/manage')[0]);

        CSRF_TOKEN = null;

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

        App.UsersRoute = Ember.Route.extend({
            activate: function() {
                Ember.run.next(function() {
                    document.title = 'mist.io - users';
                });
            },
            exit: function() {
                Mist.usersController.content.forEach(function(user) {
                    user.set('selected', false);
                });
            }
        });

        App.LogsRoute = Ember.Route.extend({
            activate: function() {
                Ember.run.next(function() {
                    document.title = 'mist.io - logs';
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

        App.UserRoute = Ember.Route.extend({
            activate: function() {
                Ember.run.next(function() {
                    document.title = 'mist.io - ' + Mist.getUserIdByUrl();
                });
            },
            redirect: function() {
                Mist.usersController.set('userRequest', Mist.getUserIdByUrl());
            },
            model: function() {
                if (Mist.usersController.loading)
                    return {id: ''};
                return Mist.usersController.getUser(Mist.getUserIdByUrl());
            }
        });


        // Ember views

        App.set('userView', UserView);
        App.set('homeView', HomeView);
        App.set('promoView', PromoView);
        App.set('userListView', UserListView);
        App.set('logListView', LogListView);
        App.set('logListItemView', LogListItemView);
        App.set('promoListView', PromoListView);
        App.set('promoCreateView', PromoCreateView);
        App.set('userActionsView', UserActionsView);
        App.set('userListItemView', UserListItemView);
        App.set('confirmationView', ConfirmationView);
        App.set('promoListItemView', PromoListItemView);


        // Ember Controllers

        App.set('usersController', UsersController.create());
        App.set('logsController', LogsController.create());
        App.set('promosController', PromosController.create());
        App.set('userSearchController', UserSearchController.create());
        App.set('userActionsController', UserActionsController.create());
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
            var x = (Date.now()/1000-date);
            var minutes = Math.floor(x / 60);
            if (minutes > 60){
                var prt_date = new Date(date*1000);
                var hour = prt_date.getHours();
                var min = prt_date.getMinutes();
                var sec = prt_date.getSeconds();
                return App.getMonthName(prt_date) + ' ' + prt_date.getDate() + ', ' + prt_date.getFullYear() + ", " + (hour < 10 ? '0' : '') + hour + ':' + (min < 10 ? '0' : '') + min + ':' + (sec < 10 ? '0' : '') + sec;
            } else if (minutes > 1) {
                return minutes + " mins ago";
            } else {
                return "just now";
            }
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

            // Add 's' for plural
            if (ret.charAt(0) != '1' &&
                (ret.indexOf('sec') > -1 ||
                ret.indexOf('min') > -1 ||
                ret.indexOf('hour') > -1))
                    ret = ret + 's';

            return ret;
        };

        App.isScrolledToBottom = function(){
            var distanceToTop = $(document).height() - $(window).height()
            var top = $(document).scrollTop();
            return distanceToTop - top < 20;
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

        return App;
    };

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

                var ajaxObject = {
                    url: url,
                    type: type,
                    headers: {
                        'Csrf-Token': csrfToken
                    },
                    data: JSON.stringify(data),
                    complete: function(jqXHR) {
                        if (jqXHR.status == 200) {
                            if (ret.success)
                                ret.success(jqXHR.responseJSON);
                        } else if (ret.error) {
                            ret.error(jqXHR.responseText, jqXHR.status);
                        }
                        if (ret.complete)
                            ret.complete(jqXHR.status == 200, jqXHR.responseJSON);
                    }
                };

                if ( data && Object.keys(data).length === 0) {
                    delete ajaxObject.data;
                }

                $.ajax(ajaxObject);

                return call;
            };
            return call.ajax();
        };
    }
});

//
//
//  Socket wrapper
//
//


function Socket (args) {

    var socket = undefined;
    var initialized = false;
    var namespace = args.namespace;

    function init () {
        if (!initialized) {
            info(namespace, 'initializing');
            handleDisconnection();
            addDebuggingWrapper();
            if (args.onInit instanceof Function)
                args.onInit(socket);
        }
        if (args.onConnect instanceof Function)
            args.onConnect(socket);
        initialized = true;
    };

    function connect () {

        if (socket === undefined) {
            socket = io.connect(namespace);
            reconnect();
        } else if (socket.socket.connected) {
            info(namespace, 'connected');
            init();
        } else if (socket.socket.connecting) {
            info(namespace, 'connecting');
            reconnect();
        } else {
            socket.socket.connect();
            reconnect();
        }
    }

    function reconnect () {
        setTimeout(connect, 500);
    }

    function handleDisconnection () {

        // keep socket connections alive by default
        if (args.keepAlive !== undefined ? args.keepAlive : true) {
            // Reconnect if connection fails
            socket.on('disconnect', function () {
                warn(namespace, 'disconnected');
                reconnect();
            });
        }
    }

    function addDebuggingWrapper () {

        // This process basically overrides the .on()
        // function to enable debugging info on every
        // response received by the client

        // 1. keep a copy of the original socket.on() function
        var sockon = socket.on;

        // 2. overide the socket's .on() function
        socket.on = function (event, callback)  {

            // i. keep a copy of the original callback
            // This is the function written by us to handle
            // the response data
            var cb = callback;

            // ii. overide callback to first print the debugging
            // information and then call the original callback function
            // (which is saved in cb variable)
            callback = function (data) {
                if (Mist.debugSocket)
                    info(Mist.prettyTime(new Date()) +
                        ' | ' + namespace + '/' + event + ' ', data);
                cb(data);
            };

            // iii. Call the original .on() function using the modified
            // callback function
            return sockon.apply(socket, arguments);
        };
    }

    connect();

    return socket;
}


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


// forEach like function on objects
function forIn () {

    var object = arguments[arguments.length - 2];
    var callback = arguments[arguments.length - 1];
    var thisArg = arguments.length == 3 ? arguments[0] : undefined;

    if (!(object instanceof Object))
        return;

    var keys = Object.keys(object);
    var keysLength = keys.length;
    for (var i = 0; i < keysLength; i++)
        callback.call(thisArg, object[keys[i]], keys[i]);
};

var TIME_MAP = {
    SECOND: 1000,
    MINUTE: 60 * 1000,
    HOUR: 60 * 60 * 1000,
    DAY: 24 * 60 * 60 * 1000,
    WEEK: 7 * 24 * 60 * 60 * 1000,
    MONTH: 30 * 24 * 60 * 60 * 1000,
    YEAR: 12 * 30 * 24 * 60 * 60 * 1000,
};
