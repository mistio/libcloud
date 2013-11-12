define('app/views/countries', [
    'text!app/templates/countries.html',
    'ember'
        ],
    /**
     * Private Key Dialog dialog
     *
     * @returns Class
     */
    function(countries_html) {
        return Ember.View.extend({

            template: Ember.Handlebars.compile(countries_html)
        });
    }
);
