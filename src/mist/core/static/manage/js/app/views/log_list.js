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


            socket: null,
            filterValue: null,
            genericTextFilter: null,

            searchJobs: null,
            searchErrors: null,
            searchRequests: null,
            searchIncidents: null,


            //
            //
            //  Initialization
            //
            //


            load: function () {
                var that = this;
                this.set('socket', Socket({
                    namespace: '/logs',
                    keepAlive: false,
                    onConnect: function () {
                        that.set('filterValue', '');
                    },
                    onInit: function (socket) {
                        socket.on('logs', function (logs) {
                            that.handleSocketResponse(logs);
                        });
                    },
                }));
                this.updateLogTime();
                Mist.logsController._setContent([]);
            }.on('didInsertElement'),


            unload: function () {
                this.get('socket').socket.disconnect();
                this.set('socket', null);
                Mist.logsController._setContent([]);
            }.on('willDestroyElement'),


            //
            //
            //  Methods
            //
            //


            updateLogTime: function () {
                if (this.$()) {
                    Ember.run(this, function () {
                        Mist.logsController.content.forEach(function (log) {
                            log.propertyWillChange('time');
                            log.propertyDidChange('time');
                        });
                    });
                    Ember.run.later(this, this.updateLogTime, 10 * TIME_MAP.SECOND);
                }
            },


            handleSocketResponse: function (logs) {
                this.set('searching', false);
                if (this.genericTextFilter.length)
                    logs = logs.filter(function (log) {
                        var keepLog = false;
                        forIn(this, log, function (value) {
                            if (typeof value == 'string') {
                                this.genericTextFilter.some(function (filter) {
                                    if (value.indexOf(filter) > -1)
                                        return keepLog = true;
                                }, this);
                            }
                        });
                        return keepLog;
                    }, this);
                Mist.logsController._prependContent(logs);
            },


            search: function () {

                var terms = this.get('filterValue').trim().toLowerCase().split(' ');

                // Generate payload
                var payload = {};
                if (terms.indexOf('error') > -1 || this.get('searchErrors')) {
                    payload.error = true;
                    terms.removeObject('error');
                }
                if (terms.indexOf('job') > -1 || this.get('searchJobs')) {
                    payload.event_type = 'job';
                    terms.removeObject('job');
                }
                if (terms.indexOf('request') > -1 || this.get('searchRequests')) {
                    payload.event_type = 'request';
                    terms.removeObject('request');
                }
                if (terms.indexOf('incident') > -1 || this.get('searchIncidents')) {
                    payload.event_type = 'incident';
                    terms.removeObject('incident');
                }

                var emailReg = /(([^<>()[\]\\.,;:\s@\"]+(\.[^<>()[\]\\.,;:\s@\"]+)*)|(\".+\"))@((\[[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\])|(([a-zA-Z\-0-9]+\.)+[a-zA-Z]{2,}))/;
                var email = null;
                terms.some(function (term) {
                    var result = term.match(emailReg);
                    if (result) {
                        email = result[0];
                        return true;
                    }
                });
                payload.email = email;
                terms.removeObject(email);

                info(payload);

                Mist.logsController._setContent([]);
                this.set('searching', true);
                this.set('genericTextFilter', terms);
                this.get('socket').emit('get_logs', payload);
            },


            //
            //
            //  Actions
            //
            //


            actions: {

                updateFilterFlags: function () {
                    var all = $('#event-all').is(":checked");
                    var error = $('#event-error').is(":checked");
                    this.setProperties({
                        searchJobs: all || error ? false : $('#event-jobs').is(":checked"),
                        searchRequests: all || error ? false : $('#event-requests').is(":checked"),
                        searchIncidents: all || error ? false : $('#event-incidents').is(":checked"),
                        searchErrors: error,
                    });
                },
            },


            //
            //
            //  Observers
            //
            //


            filterValueObserver: function () {

                var that = this;
                clearTimeout(this.filterLock);
                this.set('filterLock', setTimeout(function () {
                    that.search();
                }, 1000));
            }.observes('filterValue'),


            filterFlagsObserver: function () {

                var that = this;
                clearTimeout(this.filterLock);
                this.set('filterLock', setTimeout(function () {
                    that.search();
                }, 1000));
            }.observes('searchJobs', 'searchRequests', 'searchIncidents', 'searchErrors')
        });
    }
);
