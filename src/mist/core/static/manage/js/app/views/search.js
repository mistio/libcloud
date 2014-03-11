define('app/views/search', ['app/controllers/search' 'ember'],
    //
    //  Search View
    //
    //  @returns Class
    //
    function (SeachController) {

        'use strict';

        return Ember.View.extend({


            //
            //
            //  Properties
            //
            //


            controller: SearchController.create();


            //
            //
            //  Initialization
            //
            //



            //
            //
            //  Methods
            //
            //



            //
            //
            //  Observers
            //
            //





        });
    }
);
