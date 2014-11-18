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
                        that.search();
                    },
                    onInit: function (socket) {
                        socket.on('logs', function (logs) {
                            that.handleSocketResponse(logs);
                        });
                    },
                }));
            }.on('didInsertElement'),


            unload: function () {
                this.get('socket').disconnect();
                this.set('socket', null);
            }.on('willDestroyElement'),


            //
            //
            //  Methods
            //
            //


            handleSocketResponse: function (logs) {

                if (this.get('filterValue')) {
                    // Prepend logs

                } else {
                    // Overwrite logs
                }
            },


            search: function () {

                var terms = this.get('filterValue').trim().toLowerCase().split(' ');

                // Generate payload
                var payload = {};
                if (terms.indexOf('error') > -1) {
                    payload.error = true;
                    terms.removeObject('error');
                }
                if (terms.indexOf('request') > -1) {
                    payload.event_type = 'request';
                    terms.removeObject('request');
                }
                if (terms.indexOf('incident') > -1) {
                    payload.event_type = 'incident';
                    terms.removeObject('incident');
                }
                payload.email = terms.join(' ');

                this.get('socket').emit('get_logs', payload);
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
                }, 1500));
            }.observes('filterValue'),
        });
    }
);
