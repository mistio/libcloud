define('app/views/users', [
    'text!app/templates/users.html','ember'],
    /**
     *
     * Key page
     *
     * @returns Class
     */
    function(users_html) {
        return Ember.View.extend({
            tagName: false,

            init: function() {
                this._super();
                // cannot have template in home.pt as pt complains
                this.set('template', Ember.Handlebars.compile(users_html));
            },

            userClick: function(){
                alert('user clicked');
                Mist.set('user', this.user);
            }
        });
    }
);
