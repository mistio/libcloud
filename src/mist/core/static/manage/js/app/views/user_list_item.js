define('app/views/user_list_item', [
    'text!app/templates/user_list_item.html','ember'],
    /**
     *
     * Key page
     *
     * @returns Class
     */
    function(user_list_item_html) {
        return Ember.View.extend({
            tagName: false,

            init: function() {
                this._super();
                // cannot have template in home.pt as pt complains
                this.set('template', Ember.Handlebars.compile(user_list_item_html));
            },

            userClick: function(){
                alert('user clicked');
                warn(this.user);
                Mist.set('user', this.user);
            }
        });
    }
);
