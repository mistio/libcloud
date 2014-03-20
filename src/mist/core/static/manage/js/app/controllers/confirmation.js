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


            view: null,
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

                this.view.open();
            },


            close: function () {
                this.view.close();
                this.clear();
            },


            confirm: function (didConfirm) {
                this.callback(didConfirm);
                this.close();
            },


            clear: function () {
                this.set('text', null)
                    .set('title', null)
                    .set('callback', null);
            }
        });
    }
);
