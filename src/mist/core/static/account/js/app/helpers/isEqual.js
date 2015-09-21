define('app/helpers/isEqual', ['ember'],
    //
    //  isEqual Helper
    //
    //  @returns Class
    //
    function () {

    	'use strict'

    	return App.IsEqualHelper = Ember.Helper.extend({
            compute(params, hash) {
                return params[0] === params[1];
            }
    	});
    }
);