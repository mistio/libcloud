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


            filterValue: null,


            //
            //
            //  Methods
            //
            //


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
                payload.action = payload.email;

                info('terms', terms);
                info('payload', payload);

                //Mist.ajax.GET('/logs', payload).success(function (noparam, logs) {

                //});
                $.ajax({url:'/logs', data:payload, success: function (resp) {
                    Mist.logsController._setContent(resp);
                }});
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
