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


            includeFilters: function () {
                return this.get('filterString').toLowerCase().split(' ').filter(function (item) {
                    return item.charAt(0) !== '!';
                });
            }.property('filterString'),


            excludeFilters: function () {
                return this.get('filterString').toLowerCase().split(' ').filter(function (item) {
                    return item.charAt(0) === '!';
                });
            }.property('filterString'),


            //
            //
            //  Pseudo-Private Methods
            //
            //


            _filterContent: function () {
                var output = this.get('content');
                output = this._filterInclude(output);
                output = this._filterExclude(output);
                return output;
            },


            _filterInclude: function (array) {

                var filters = this.get('includeFilters');

                if (!filters.length)
                    return array;

                return array.filter(function (item) {
                    return filters.every(function (filter) {
                        var include = false;
                        forIn(this, item, function (value) {
                            return include |= this._textInString(filter, value);
                        });
                        return include;
                    }, this);
                }, this);
            },


            _filterExclude: function (array) {

                var filters = this.get('excludeFilters');

                if (!filters.length)
                    return array;

                return array.filter(function (item) {
                    return filters.any(function (filter) {
                        var exclude = false;
                        forIn(this, item, function (value) {
                            return exclude |= this._textInString(filter, value);
                        });
                        return exclude;
                    }, this);
                }, this);
            },


            _textInString: function (text, str) {
                if (typeof str != 'string')
                    return false;
                return str.toLowerCase().indexOf(text) > -1;
            }
        });
    }
);
