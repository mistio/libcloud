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


            notify: function (text, delay) {
                $('#notification-popup').show().find('h1').text(text);
                Ember.run.later(function () {
                    $('#notification-popup').hide();
                }, delay || 3000);
            }
        });
    }
);
