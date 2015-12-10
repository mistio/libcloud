define('app/views/token', ['ember'],
    /**
     *  Token Item View
     *
     *  @returns Class
     */
    function () {

        'use strict';

        return App.TokenItemComponent = Ember.Component.extend({

            //
            //  Properties
            //
            layoutName: 'token',
            token: null,

        });
    }
)
