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
            tagName: false,

            init: function() {
                this._super();
                // cannot have template in home.pt as pt complains
                this.set('template', Ember.Handlebars.compile(user_html));
            },
            
            su: function(){
                email = Mist.user.email;
                window.location = "/su?email=" + email;
            },            
        });
    }
);
