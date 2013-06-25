define('app/views/user', [
    'text!app/templates/user.html','ember'],
    /**
     *
     * Key page
     *
     * @returns Class
     */
    function(user_html) {
        return Ember.View.extend({
            template: Ember.Handlebars.compile(user_html)
        });
    }
);
