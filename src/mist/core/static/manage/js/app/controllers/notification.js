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
            //  Properties
            //
            //


            popupId: '#notification-popup',


            //
            //
            //  Methods
            //
            //


            open: function () {
                $(this.popupId).show();
            },


            close: function () {
                $(this.popupId).hide()
            },


            setText: function (text) {
                $(this.popupId).find('h1').text(text);
            },


            notify: function (text, delay) {
                this.open();
                this.setText(text);
                Ember.run.later(this, function () {
                    this.close();
                }, delay || 3000);
            }
        });
    }
);
