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
            noMoreLogs: false,
            lastLogTimestamp: null,
            includeFilters: [],
            excludeFilters: [],
            flags: ['job', 'shell', 'error', 'request', 'session', 'incident'],


            //
            //
            //  Initialization
            //
            //


            load: function () {
                this._initializeController();
                this._initializeSocket();
                this._updateLogTime();
                this._initializeScrolling();
                this.search();
                Mist.l = this;
            }.on('didInsertElement'),


            unload: function () {
                Mist.logs.kill();
            }.on('willDestroyElement'),


            //
            //
            //  Methods
            //
            //


            search: function () {
                if (!Mist.logs.socket.socket.connected)  {
                    Ember.run.later(this, function () {
                        this.search();
                    }, 350);
                    return;
                }
                if (this.get('noMoreLogs'))
                    return;
                this.set('fetchingHistory', true);
                var filter = this._processFilterString();

                this.set('payload', this._generatePayload());
                Mist.logs.emit('get_logs', this.get('payload'));
            },


            filter: function (array) {
                var output = slice(array);
                output = this._filterIncludeFlags(output);
                output = this._filterExcludeFlags(output);
                output = this._filterIncludeEmails(output);
                output = this._filterExcludeEmails(output);
                output = this._filterIncludeTerms(output);
                output = this._filterExcludeTerms(output);
                return output;
            },


            handleResponse: function (logs) {
                if (logs.length)
                    this.set('lastLogTimestamp', logs[logs.length - 1].time);
                else
                    this.set('noMoreLogs', true);
                this.set('fetchingHistory', false);
                Ember.run(this, function () {
                    Mist.logsController._appendContent(
                        this.filter(logs)
                    );
                });
                if (logs.length && Mist.logsController.content.length < 30) {
                    this.set('disableScrollFetch', true);
                    Ember.run.later(this, function () {
                        this.search();
                    }, 500);
                } else {
                    this.set('disableScrollFetch', false);
                }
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
                Mist.get('logs').on('logs', function (logs) {
                    that.handleResponse(logs);
                });
                Mist.get('logs').on('event', function (logs) {
                    that.handleStream(logs);
                });
            },


            _initializeController: function () {
                Mist.logsController.clear();
            },


            _initializeScrolling: function () {
                var that = this;
                Ember.run.later(function () {
                    $(window).on('scroll', function (e) {
                        Ember.run.once(function () {
                            if (Mist.isScrolledToBottom() &&
                                !that.disableScrollFetch &&
                                !that.fetchingHistory) {
                                    that.search();
                            }
                        });
                    });
               }, 1000);
            },


            _processFilterString: function () {

                var filter = this.get('filterString').toLowerCase();

                // Remove duplicate words
                filter = filter.split(' ').unique();

                // Extract include terms
                var includeTerms = filter.filter(function (word) {
                    return word.charAt(0) !== '!';
                });
                filter = filter.removeObjects(includeTerms);

                // Extract exclude terms
                var excludeTerms = filter.map(function (word) {
                    return word.slice(1); // remove "!" char
                });

                // Extract include flags
                var includeFlags = includeTerms.filter(function (term) {
                    return this.get('flags').indexOf(term) > -1;
                }, this);
                includeTerms.removeObjects(includeFlags);

                // Extract exclude flags
                var excludeFlags = excludeTerms.filter(function (term) {
                    return this.get('flags').indexOf(term) > -1;
                }, this);
                excludeTerms.removeObjects(excludeFlags);

                // Extract include emails
                var includeEmails = includeTerms.filter(function (term) {
                    var result = term.match(EMAIL_REGEX);
                    return result ? result[0] : false;
                });
                includeTerms.removeObjects(includeEmails);

                // Extract exclude emails
                var excludeEmails = excludeTerms.filter(function (term) {
                    var result = term.match(EMAIL_REGEX);
                    return result ? result[0] : false;
                });
                excludeTerms.removeObjects(excludeEmails);

                this.setProperties({
                    includeTerms: includeTerms,
                    excludeTerms: excludeTerms,
                    includeFlags: includeFlags,
                    excludeFlags: excludeFlags,
                    includeEmails: includeEmails,
                    excludeEmails: excludeEmails,
                });
/*
                info('includeTerms', includeTerms);
                info('excludeTerms', excludeTerms);
                info('includeFlags', includeFlags);
                info('excludeFlags', excludeFlags);
                info('includeEmails', includeEmails);
                info('excludeEmails', excludeEmails);
*/
            },


            _getLastLogTimestamp: function () {
                return this.get('lastLogTimestamp') || Date.now();
            },


            _filterIncludeTerms: function (array) {

                var filters = this.get('includeTerms');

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


            _filterIncludeEmails: function (array) {

                var emails = this.get('includeEmails');

                if (!emails.length)
                    return array;

                var output = [];
                emails.forEach(function (email) {
                    output.pushObjects(
                        array.filterBy('email', email)
                    );
                });

                return output;
            },


            _filterExcludeEmails: function (array) {

                var emails = this.get('excludeEmails');

                if (!emails.length)
                    return array;

                var output = [];
                emails.forEach(function (email) {
                    output.pushObjects(
                        array.rejectBy('email', email)
                    );
                });

                return output;
            },


            _filterIncludeFlags: function (array) {

                var flags = this.get('includeFlags');

                if (!flags.length)
                    return array;

                var output = [];
                flags.forEach(function (flag) {

                    // Check for errors
                    if (flag == 'error') {
                        output.pushObjects(
                            array.filterBy('error', true)
                        );
                    // Check for event type
                    } else {
                        output.pushObjects(
                            array.filterBy('type', flag)
                        );
                    }
                }, this);

                return output;
            },


            _filterExcludeFlags: function (array) {

                var flags = this.get('excludeFlags');

                if (!flags.length)
                    return array;

                var output = [];
                flags.forEach(function (flag) {

                    // Check for errors
                    if (flag == 'error')
                        output.pushObjects(
                            array.rejectBy('error', true)
                        );

                    // Check for event type
                    else
                        output.pushObjects(
                            array.rejectBy('type', flag)
                        );
                });

                return output;
            },


            _filterExcludeTerms: function (array) {

                var filters = this.get('excludeTerms');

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


            _generatePayload: function () {

                var payload = {
                    limit: 300
                };

                var inFlags = slice(this.get('includeFlags'));
                var exFlags = slice(this.get('excludeFlags'));
                var inEmails = this.get('includeEmails');
                var exEmails = this.get('excludeEmails');

                // Error flag
                var isError = undefined;
                if (inFlags.indexOf('error') > -1) {
                    isError = true;
                    inFlags.pop('error');
                } else if (exFlags.indexOf('error') > -1) {
                    isError = false;
                    exFlags.pop('error');
                }
                if (isError !== undefined)
                    payload.error = isError;

                // Event type flag
                if (inFlags.length == 1 && !exFlags.length)
                    payload.event_type = inFlags[0];

                // Emails
                if (inEmails.length == 1 && !exEmails.length)
                    payload.email = inEmails[0];

                if (this.get('lastLogTimestamp'))
                    payload.stop = this.get('lastLogTimestamp');

                return payload;
            },


            actions: {

                updateFilterFlags: function (flag) {
                    var newFilterString = this.get('filterString');
                    this.get('flags').forEach(function (f) {
                        newFilterString = newFilterString.replace(f, '');
                        newFilterString = newFilterString.replace('!'+f, '');
                    });
                    if (flag !== ' all')
                        this.set('filterString', newFilterString + ' ' + flag)
                    this.newSearch(300);
                }
            },

            newSearch: function (interval) {
               var that = this;
               this.set('filterString', this.get('filterString').split(' ').unique().join(' '));
               clearTimeout(this.searchLock);
               this.set('searchLock', setTimeout(function () {
                   Mist.logsController.clear();
                   that.set('noMoreLogs', false);
                   that.set('lastLogTimestamp', null);
                   that.search();
               }, interval || 700))
           },


            //
            //
            // Observer
            //
            //


            filterStringObserver: function () {
                Ember.run.once(this, 'newSearch');
            }.observes('filterString')
        });
    }
);
