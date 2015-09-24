define('app/templates/templates', ['ember'], function() {
    warn('raw templates');
    return function (callback) {
      require([
        'text!app/templates/application.hbs',
        'text!app/templates/confirmation.hbs',
        'text!app/templates/home.hbs',
        'text!app/templates/index.hbs',
        'text!app/templates/log_list.hbs',
        'text!app/templates/log_list_item.hbs',
        'text!app/templates/logs.hbs',
        'text!app/templates/promo.hbs',
        'text!app/templates/promo_create.hbs',
        'text!app/templates/promo_list.hbs',
        'text!app/templates/promo_list_item.hbs',
        'text!app/templates/promos.hbs',
        'text!app/templates/user.hbs',
        'text!app/templates/user_actions.hbs',
        'text!app/templates/user_list.hbs',
        'text!app/templates/user_list_item.hbs',
        'text!app/templates/users.hbs',
      ], function () {
        Ember.TEMPLATES['application'] = Ember.Handlebars.compile(arguments[0]);
        Ember.TEMPLATES['confirmation'] = Ember.Handlebars.compile(arguments[1]);
        Ember.TEMPLATES['home'] = Ember.Handlebars.compile(arguments[2]);
        Ember.TEMPLATES['index'] = Ember.Handlebars.compile(arguments[3]);
        Ember.TEMPLATES['log_list'] = Ember.Handlebars.compile(arguments[4]);
        Ember.TEMPLATES['log_list_item'] = Ember.Handlebars.compile(arguments[5]);
        Ember.TEMPLATES['logs'] = Ember.Handlebars.compile(arguments[6]);
        Ember.TEMPLATES['promo'] = Ember.Handlebars.compile(arguments[7]);
        Ember.TEMPLATES['promo_create'] = Ember.Handlebars.compile(arguments[8]);
        Ember.TEMPLATES['promo_list'] = Ember.Handlebars.compile(arguments[9]);
        Ember.TEMPLATES['promo_list_item'] = Ember.Handlebars.compile(arguments[10]);
        Ember.TEMPLATES['promos'] = Ember.Handlebars.compile(arguments[11]);
        Ember.TEMPLATES['user'] = Ember.Handlebars.compile(arguments[12]);
        Ember.TEMPLATES['user_actions'] = Ember.Handlebars.compile(arguments[13]);
        Ember.TEMPLATES['user_list'] = Ember.Handlebars.compile(arguments[14]);
        Ember.TEMPLATES['user_list_item'] = Ember.Handlebars.compile(arguments[15]);
        Ember.TEMPLATES['users'] = Ember.Handlebars.compile(arguments[16]);
        callback();
        info('loaded raw templates');
      });
      return;
    }
});
