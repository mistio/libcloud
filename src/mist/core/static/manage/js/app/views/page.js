define('app/views/page', ['ember'],
    //
    //  Page View
    //
    //  @returns Class
    //
    function () {

        'use strict';

        return Ember.View.extend({


            //
            //
            //  Initialization
            //
            //


            didInsertElement: function () {
                $('.ui-page-active').parent().trigger('create');
            }
        });
    }
);
