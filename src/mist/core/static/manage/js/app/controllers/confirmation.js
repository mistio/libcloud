define('app/controllers/confirmation', ['ember'],
    //
    //  Confirmation Controller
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


            text: null,
            title: null,
            callback: null,


            //
            //
            //  Methods
            //
            //


            open: function (text, title, callback) {
                this.set('text', text)
                    .set('title', title)
                    .set('callback', callback);

                $('#confirmation-popup').popup('open');
            },


            close: function () {
                $('#confirmation-popup').popup('close');
            },


            confirm: function (didConfirm) {
                this.close();
                this.callback(didConfirm);
                this.clear();
            },


            clear: function () {
                this.set('text', null)
                    .set('title', null)
                    .set('callback', null);
            }
        });
    }
);
