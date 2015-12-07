define('app/helpers/isContained', ['ember'],
    //
    //  isContained Helper
    //
    //  @returns Class
    //
    function () {

    	'use strict';

    	return App.IsContainedHelper = Ember.Helper.extend({
            compute: function(params, hash) {
                return params[1].length && params[1].contains(params[0]);
            }
    	});
    }
);
