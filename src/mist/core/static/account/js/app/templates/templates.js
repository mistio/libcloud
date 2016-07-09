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
            'text!app/templates/feedback.hbs',
            'text!app/templates/session.hbs',
            'text!app/templates/token.hbs',
            'text!app/templates/dialog.hbs',
            'text!app/templates/organization_item.hbs'
        ], function () {
            Ember.TEMPLATES['application'] = Ember.HTMLBars.compile(arguments[0]);
            Ember.TEMPLATES['index'] = Ember.HTMLBars.compile(arguments[1]);
            Ember.TEMPLATES['home'] = Ember.HTMLBars.compile(arguments[2]);
            Ember.TEMPLATES['messagebox'] = Ember.HTMLBars.compile(arguments[3]);
            Ember.TEMPLATES['plan'] = Ember.HTMLBars.compile(arguments[4]);
            Ember.TEMPLATES['user_menu'] = Ember.HTMLBars.compile(arguments[5]);
            Ember.TEMPLATES['feedback'] = Ember.HTMLBars.compile(arguments[6]);
            Ember.TEMPLATES['session'] = Ember.HTMLBars.compile(arguments[7]);
            Ember.TEMPLATES['token'] = Ember.HTMLBars.compile(arguments[8]);
            Ember.TEMPLATES['dialog'] = Ember.HTMLBars.compile(arguments[9]);
            Ember.TEMPLATES['organization_item'] = Ember.Handlebars.compile(arguments[10]);
            callback();
        });
        return;
    }
})
