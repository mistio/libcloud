define('app/models/log', ['ember'],
    //
    //  Log Model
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


            _id: null,
            email: null,
            time: null,
            action: null,
            backendId: null,
            machineId: null,
            mode: null,


            //
            //
            //  Computed Properties
            //
            //


            prettyTime: function () {
                return this.time ? Mist.prettyDateTime(new Date(this.time)) : 'never';
            }.property('time'),

            //
            //
            //  Initialization
            //
            //


            init: function () {
            }
        });
    }
);
