define('app/templates/templates', ['ember'], function() {
	return function (callback) {
		info('load raw templates');

		require([
			'text!app/templates/application.hbs',
			'text!app/templates/index.hbs',
			'text!app/templates/home.hbs',
			'text!app/templates/messagebox.hbs',
			'text!app/templates/plan.hbs',
			'text!app/templates/user_menu.hbs',
			'text!app/templates/countries.hbs',
			'text!app/templates/feedback.hbs'
		], function () {
			Ember.TEMPLATES['application'] = Ember.HTMLBars.compile(arguments[0]);
			Ember.TEMPLATES['index'] = Ember.HTMLBars.compile(arguments[1]);
			Ember.TEMPLATES['home'] = Ember.HTMLBars.compile(arguments[2]);
			Ember.TEMPLATES['messagebox'] = Ember.HTMLBars.compile(arguments[3]);
			Ember.TEMPLATES['plan'] = Ember.HTMLBars.compile(arguments[4]);
			Ember.TEMPLATES['user_menu'] = Ember.HTMLBars.compile(arguments[5]);
			Ember.TEMPLATES['countries'] = Ember.HTMLBars.compile(arguments[6]);
			Ember.TEMPLATES['feedback'] = Ember.HTMLBars.compile(arguments[7]);
			callback();
		});
		return;
	}
})
