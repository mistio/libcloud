define('app/views/home', ['app/views/page', 'text!app/templates/home.html', 'ember'],
    /**
     *
     * Home page
     *
     * @returns Class
     */
    function(PageView, home_html) {
        return PageView.extend({

            template: Ember.Handlebars.compile(home_html),

            load: function() {
                info('hello');
            }.on('didInsertElement')
        });
    }
);
