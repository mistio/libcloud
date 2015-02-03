define('app/controllers/filterable_array', ['ember'],
    //
    //  Filterable Array Controller
    //
    //  @returns Class
    //
    function () {

        'use strict';

        return Ember.ArrayController.extend(Ember.Evented, {


            //
            //
            //  Properties
            //
            //


            content: [],
            filterString: '',


            //
            //
            //  Computed Properties
            //
            //


            output: function () {
                return this._filterContent();
            }.property(
                'includeFilters.@each',
                'excludeFilters.@each',
                'content.@each'
            ),





            //
            //
            //  Pseudo-Private Methods
            //
            //


        });
    }
);
