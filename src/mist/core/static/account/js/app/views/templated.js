define('app/views/templated', ['ember'],
    //
    //  Templated View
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


            init: function () {

                this._super();
                Ember.run.next(function(){
                    $('body').enhanceWithin();
                });
                //this.set('template', this.templateForName(this.getName()));
            }
        });
    }
);
