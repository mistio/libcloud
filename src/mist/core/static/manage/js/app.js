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
        openShells: new Array(),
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



    /*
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

    initialize = function () {

        // JQM init event

        $(document).bind('mobileinit', function() {

            $.mobile.ajaxEnabled = false;
            $.mobile.pushStateEnabled = false;
            $.mobile.linkBindingEnabled = false;
            $.mobile.hashListeningEnabled = false;
            $.mobile.ignoreContentEnabled = true;
            $.mobile.panel.prototype._bindUpdateLayout = function(){};
            $('body').css('overflow','auto');
            Ember.run.next(function () {
                $('#dummy-page').remove();
                $('.ui-page-active').parent().trigger('create');
                $('#splash').fadeOut(650);
            }, 500);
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
        App.set('baseUrl', window.location.href.split('/manage')[0]);

        CSRF_TOKEN = null;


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






    	App.set('logs', new Socket({
    	    namespace: '/manage_logs',
            onInit: function (socket) {
                setupLogsSocketEvents(socket);
            }
    	}));

        return App;
    };


    //
    //
    //  Ajax Wrapper
    //
    //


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
                                ret.success(jqXHR.responseJSON, jqXHR);
                        } else if (ret.error) {
                            ret.error(jqXHR.responseText, jqXHR.status, jqXHR);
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
//  Socket Wrapper
//
//



function Socket (args) {

    if (!window.EventHandler)
        window.EventHandler = Ember.Object.extend(Ember.Evented, {});

    return Ember.Object.extend({


        //
        //
        //  Properties
        //
        //


        events: null,
        socket: null,
        namespace: null,


        //
        //
        //  Public Methods
        //
        //


        load: function (args) {

            this._log('initializing');
            this._parseArguments(args);
            this.set('socket', io.connect(this.get('namespace')));
            this.set('events', EventHandler.create());

            var that = this;
            this._connect(function () {
                that._handleDisconnection();
                if (that.onInit instanceof Function)
                    that.onInit(that);
            });
        }.on('init'),


        on: function (event) {
            var that = this;
            var events = this.get('events');
            var socket = this.get('socket');

            events.on.apply(events, arguments);
            if (!socket.$events || !socket.$events[event])
                socket.on(event, function (response) {
                    that._log('/'+ event, 'RECEIVE', response);
                    events.trigger.call(events, event, response);
                });
            return this;
        },


        off: function () {
            var events = this.get('events');
            events.off.apply(events, arguments);
            return this;
        },


        emit: function () {
            var args = slice(arguments)
            this._log('/'+args[0], 'EMIT', args);
            var socket = this.get('socket');
            socket.emit.apply(socket, arguments);
            return this;
        },


        kill: function () {
            this.set('keepAlive', false);
            var socket = this.get('socket');
            socket.socket.disconnect();
            if (socket.$events)
                for (event in socket.$events)
                    delete socket.$events[event];
            return this;
        },


        //
        //
        //  Private Methods
        //
        //


        _connect: function (callback) {

            var socket = this.get('socket');

            if (socket.socket.connected) {
                this._log('connected');
                if (callback instanceof Function)
                    callback();
                if (this.onConnect instanceof Function)
                    this.onConnect(this);
            } else if (socket.socket.connecting) {
                this._log('connecting');
                this._reconnect(callback);
            } else {
                socket.socket.connect();
                this._reconnect(callback);
            }
        },


        _reconnect: function (callback) {
            Ember.run.later(this, function () {
                this._connect(callback);
            }, 500);
        },


        _parseArguments: function (args) {
            forIn(this, args, function (value, property) {
                this.set(property, value);
            });
        },


        _handleDisconnection: function () {
            var that = this;
            this.get('socket').on('disconnect', function () {
                that._log('disconnected');
                // keep socket connections alive by default
                if (that.get('keepAlive') !== undefined ? that.get('keepAlive') : true)
                    that._reconnect();
            });
        },


        _log: function () {
            if (!DEBUG_SOCKET)
                return;
            var args = slice(arguments);
            var preText = new Date().getPrettyTime() +
                ' | ' + this.get('namespace');
            args.unshift(preText);
            console.log.apply(console, args);
        },

    }).create(args);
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
        return false;

    var keys = Object.keys(object);
    var keysLength = keys.length;
    for (var i = 0; i < keysLength; i++) {
        var ret = callback.call(thisArg, object[keys[i]], keys[i]);
        if (ret === true)
            return true;
    }
    return false;
};


function slice (args) {
    return Array.prototype.slice.call(args);
};


//
//
//  PROTOTYPE EXTENTIONS
//
//



String.prototype.decapitalize = function () {
    return this.charAt(0).toLowerCase() + this.slice(1);
};

Date.prototype.isFuture = function () {
    return this > new Date();
};

Date.prototype.getPrettyTime = function (noSeconds) {

    var hour = this.getHours();
    var min = this.getMinutes();
    var sec = this.getSeconds();

    var ret = (hour < 10 ? '0' : '') + hour + ':' +
        (min < 10 ? '0' : '') + min +
        (noSeconds ? '' : (':' + (sec < 10 ? '0' : '') + sec));

    return ret;
}

Date.prototype.getPrettyDate = function (shortMonth) {
    return this.getMonthName(shortMonth) + ' ' + this.getDate() + ', ' + this.getFullYear();
}

Date.prototype.getPrettyDateTime = function (shortMonth, noSeconds) {
    return this.getPrettyDate(shortMonth) + ', ' + this.getPrettyTime(noSeconds);
}

Date.prototype.getMonthName = function (short) {
    if (short)
        return ['Jan','Feb','Mar','Apr','May','Jun','Jul',
            'Aug','Sep','Oct','Nov','Dec'][this.getMonth()];
    return ['January','February','March','April','May','June','July',
        'August','September','October','November','December'][this.getMonth()];
}

Date.prototype.diffToString = function (date) {

    var diff = this - date;
    var ret = '';

    if (diff < TIME_MAP.MINUTE)
        ret = parseInt(diff / TIME_MAP.SECOND) + ' sec';
    else if (diff < TIME_MAP.HOUR)
        ret = parseInt(diff / TIME_MAP.MINUTE) + ' min';
    else if (diff < TIME_MAP.DAY)
        ret = parseInt(diff / TIME_MAP.HOUR) + ' hour';
    else if (diff < TIME_MAP.MONTH)
        ret = parseInt(diff / TIME_MAP.DAY) + ' day';
    else if (diff < TIME_MAP.YEAR)
        ret = parseInt(diff / TIME_MAP.MONTH) + ' month';
    else
        ret = 'TOO LONG!';

    // Add 's' for plural
    if (ret.split(' ')[0] != '1')
        ret = ret + 's';

    return ret;
};

Date.prototype.getTimeFromNow = function () {

    var now = new Date();
    var diff = now - this;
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
        ret = this.getMonthName(true) +  ' ' + this.getDate();

    if (ret.indexOf('sec') > -1 ||
        ret.indexOf('min') > -1 ||
        ret.indexOf('hour') > -1) {

        // Add 's' for plural
        if (ret.split(' ')[0] != '1')
            ret = ret + 's';

        ret = ret + ' ago';
    }

    return ret;
}


Array.prototype.toStringByProperty = function (property) {
    return this.map(function (object) {
        return object[property];
    }).join(', ');
}


var TIME_MAP = {
    SECOND: 1000,
    MINUTE: 60 * 1000,
    HOUR: 60 * 60 * 1000,
    DAY: 24 * 60 * 60 * 1000,
    WEEK: 7 * 24 * 60 * 60 * 1000,
    MONTH: 30 * 24 * 60 * 60 * 1000,
    YEAR: 12 * 30 * 24 * 60 * 60 * 1000,
};

var EMAIL_REGEX = /(([^<>()[\]\\.,;:\s@\"]+(\.[^<>()[\]\\.,;:\s@\"]+)*)|(\".+\"))@((\[[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\])|(([a-zA-Z\-0-9]+\.)+[a-zA-Z]{2,}))/;

Array.prototype.unique = function() {
    var unique = [];
    for (var i = 0; i < this.length; i++) {
        if (unique.indexOf(this[i]) == -1) {
            unique.push(this[i]);
        }
    }
    return unique;
};*/
