define('app/views/home', ['app/views/page', 'text!app/templates/home.html', 'ember'],
    /**
     *  Home View
     *
     *  @returns Class
     */
    function(PageView, home_html) {
        return PageView.extend({

            /**
             *  Properties
             */

            template: Ember.Handlebars.compile(home_html)

        });
    }
);
