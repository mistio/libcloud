define('app/views/log_list', [
        'app/views/page',
        'app/controllers/filterable_array'
    ],
    //
    //  Promo List View
    //
    //  @returns Class
    //
    function (PageView, FilterableArrayController) {

        'use strict';

        return PageView.extend({


            //
            //
            //  Properties
            //
            //


            logs: null,
            payload: {},
            filterString: '',
            flags: ['job', 'shell', 'error', 'request', 'session', 'incident'],


            //
            //
            //  Computed Properties
            //
            //


            renderedLogs: function () {
                    if (!this.get('logs'))
                        return [];
                    return this.get('logs').get('output').sortBy('time').reverse();
            }.property('logs.content.@each'),


            //
            //
            //  Initialization
            //
            //


            load: function () {
                this._initializeController();
                this._initializeSocket();
                Mist.l = this;
            }.on('didInsertElement'),


            unload: function () {
                this.socket.kill();
            }.on('willDestroyElement'),


            //
            //
            //  Methods
            //
            //


            search: function () {
                Mist.logsController.clear();
                var filter = this._processFilterString();
                this.get('logs').set('filterString', filter);
                this.get('payload').end = this._getLastLogTimestamp();
                this.get('socket').emit('get_logs', this.get('payload'));
            },


            handleResponse: function (logs) {
                Ember.run(this, function () {
                    Mist.logsController._prependContent(logs);
                });
            },


            //
            //
            //  Pseudo-Private Methods
            //
            //


            _initializeSocket: function () {
                var that = this;
                this.set('socket', new Socket ({
                    keepAlive: true,
                    namespace: '/logs',
                    onInit: function (socket) {
                        socket.on('logs', function (logs) {
                            that.handleResponse(logs);
                        });
                        that.search();
                    }
                }));
            },


            _initializeController: function () {
                Mist.logsController.clear();
                this.set('logs', FilterableArrayController.create({
                    content: Mist.logsController.content,
                }));
            },


            _processFilterString: function () {
                var filter = this.get('filterString').toLowerCase();
                filter = this._extractEmail(filter);
                filter = this._extractFlags(filter);
                return filter;
            },


            _extractEmail: function (filter) {
                var email = filter.match(EMAIL_REG);
                this.payload.email = email ? email[0] : '';
                return email ? filter.replace(email[0], '') : filter;
            },


            _extractFlags: function (filter) {
                this.get('flags').forEach(function (flag) {
                    if (filter.indexOf(flag) > -1) {
                        this.payload.event_type = flag;
                        filter.replace(flag, '');
                    }
                }, this);
                return filter;
            },


            _getLastLogTimestamp: function () {
                var logs = this.get('renderedLogs');
                if (!logs.length)
                    return Date.now();
                return parseInt(logs[logs.length - 1].time);
            },


            //
            //
            // Observer
            //
            //


            filterStringObserver: function () {
                var that = this;
                clearTimeout(this.searchLock);
                this.set('searchLock', setTimeout(function () {
                    that.search();
                }, 700))
            }.observes('filterString')
        });
    }
);
