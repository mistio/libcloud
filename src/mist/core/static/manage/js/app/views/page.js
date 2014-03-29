define('app/views/page', ['app/views/templated', 'ember'],
    //
    //  Page View
    //
    //  @returns Class
    //
    function (TemplatedView) {

        'use strict';

        return TemplatedView.extend({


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
