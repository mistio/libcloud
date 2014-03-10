define('app/views/page', ['ember'],
    /**
     *  Page View
     *
     *  @returns Class
     */
    function () {
        return Ember.View.extend({

            /**
             *  Initialization
             */
            
            didInsertElement: function () {
                if ($('.ui-page-active').page) {
                    $('.ui-page-active').page();
                }
            }
        });
    }
);
