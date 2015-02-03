define('app/views/log_list', ['app/views/page'],
    //
    //  Promo List View
    //
    //  @returns Class
    //
    function (PageView) {

        'use strict';

        return PageView.extend({


            //
            //
            //  Properties
            //
            //


            payload: {},
            procFilter: '',
            filterString: '',
            flags: ['job', 'shell', 'error', 'request', 'session', 'incident'],


            //
            //
            //  Computed Properties
            //
            //


            includeFilters: function () {
                return this.get('procFilter').toLowerCase().split(' ').filter(function (item) {
                    return item.charAt(0) !== '!';
                });
            }.property('procFilter'),


            excludeFilters: function () {
                return this.get('procFilter').toLowerCase().split(' ').filter(function (item) {
                    return item.charAt(0) === '!';
                }).map(function (item) {
                    return item.slice(1);
                });
            }.property('procFilter'),


            //
            //
            //  Initialization
            //
            //


            load: function () {
                this._initializeController();
                this._initializeSocket();
                this._updateLogTime();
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
                var filter = this._processFilterString();
                this.set('procFilter', filter);
                this.get('payload').stop = this._getLastLogTimestamp();
                this.get('payload').limit = 200;
                this.get('socket').emit('get_logs', this.get('payload'));
            },


            filter: function (array) {
                var output = slice(array);
                output = this._filterInclude(output);
                output = this._filterExclude(output);
                output = this._filterFlags(output);
                return output;
            },


            handleResponse: function (logs) {
                Ember.run(this, function () {
                    Mist.logsController._appendContent(
                        this.filter(logs)
                    );
                });
            },


            handleStream: function (log) {
                Ember.run(this, function () {
                    Mist.logsController._prependContent(
                        this.filter([log])
                    )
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
                Mist.get('logs').on('event', function (logs) {
                    that.handleStream(logs);
                });
            },


            _initializeController: function () {
                Mist.logsController.clear();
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
                this.payload.error = false;
                this.get('flags').forEach(function (flag) {
                    if (filter.indexOf(flag) > -1) {
                        if (flag == 'error')
                            this.payload.error = true;
                        else
                            this.payload.event_type = flag;
                        filter = filter.replace(flag, '');
                    }
                }, this);
                return filter;
            },


            _getLastLogTimestamp: function () {
                var logs = Mist.logsController.content;
                if (!logs.length)
                    return Date.now();
                return logs[logs.length - 1].time;
            },


            _filterInclude: function (array) {

                var filters = this.get('includeFilters');

                if (!filters.length)
                    return array;

                return array.filter(function (item) {
                    return filters.every(function (filter) {
                        var include = false;
                        forIn(this, item, function (value) {
                            return include = this._textInString(filter, value);
                        });
                        return include;
                    }, this);
                }, this);
            },


            _filterExclude: function (array) {

                var filters = this.get('excludeFilters');

                if (!filters.length)
                    return array;

                return array.filter(function (item) {
                    return filters.every(function (filter) {
                        var exclude = false;
                        forIn(this, item, function (value) {
                            return exclude = this._textInString(filter, value);
                        });
                        return !exclude;
                    }, this);
                }, this);
            },


            _filterFlags: function (array) {

                var flag = this.get('payload').event_type;
                var error = this.get('payload').error;

                if (!flag && !error)
                    return array;

                return array.filter(function (item) {
                    if (error)
                        return item.error;
                    return item.type == flag;
                });
            },


            _textInString: function (text, str) {
                if (typeof str != 'string')
                    return false;
                return str.toLowerCase().indexOf(text) > -1;
            },

            _updateLogTime: function () {
               if (this.$()) {
                   Ember.run(this, function () {
                       Mist.logsController.content.forEach(function (log) {
                           log.propertyWillChange('time');
                           log.propertyDidChange('time');
                       });
                   });
                   Ember.run.later(this, this._updateLogTime, 10 * TIME_MAP.SECOND);
               }
           },


            //
            //
            // Observer
            //
            //


            filterStringObserver: function () {
                if (!this.get('socket'))
                    return;
                var that = this;
                clearTimeout(this.searchLock);
                this.set('searchLock', setTimeout(function () {
                    Mist.logsController.clear();
                    that.search();
                }, 700))
            }.observes('filterString')
        });
    }
);
