define('app/views/users', [
    'text!app/templates/users.html','ember'],
    /**
     *
     * Users page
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
                Mist.set('user', user);
            },
            deleteUser: function(){
                var machine = this.machine;
                Mist.confirmationController.set("title", 'Delete User');
                Mist.confirmationController.set("text", 'Are you sure you want to delete ' +
                        user.email +' ?');
                /* Mist.confirmationController.set("callback", function(){
                    machine.reboot();
                    window.history.go(-1);
                }); */
                Mist.confirmationController.set("fromDialog", true);
                Mist.confirmationController.show();
            },
        });
    }
);
