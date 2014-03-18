define('app/controllers/notification', ['ember'],
    //
    //  Notification Controller
    //
    //  @returns Class
    //
    function () {

        'use strict';

        return Ember.Object.extend({


            //
            //
            //  Methods
            //
            //


            notify: function (message, milliseconds) {

                $('#notification-popup').show().find('h1').text(message);

                Ember.run.later(function () {
                    $('#notification-popup').hide();
                }, milliseconds || 3000);
            }
        });
    }
);
