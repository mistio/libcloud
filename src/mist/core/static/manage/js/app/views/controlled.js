define('app/views/controlled', ['ember'],
    //
    //  Controlled View
    //
    //  @returns Class
    //
    function () {

        'use strict';

        return Ember.View.extend({


            //
            //
            //  Properties
            //
            //


            controllerName: null,


            //
            //
            //  Initialization
            //
            //


            init: function () {
                this._super();
                this.set('controllerName', Mist.getViewName(this) + 'Controller');
            },


            didInsertElement: function () {
                this._super();
                Mist.get(this.controllerName).set('view', this);
            },


            willDestroyElement: function () {
                this._super();
                Mist.get(this.controllerName).set('view', null);
            }
        });
    }
);
