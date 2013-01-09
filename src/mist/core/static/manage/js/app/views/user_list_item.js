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

            machineSelected: function(){
                log('selected changed');

                var that = this;

                Em.run.next(function() {
                    try {
                        that.get('parentView').$().find("input[type='checkbox']").checkboxradio('refresh');
                    } catch (e) {
                        if (that.get('parentView') != null) {
                          that.get('parentView').$().find("input[type='checkbox']").checkboxradio();
                        }
                    }

                    var len = $('#users-list input:checked').length; //FIXME use data instead of DOM
                    if (len > 0) {
                        $('#users .users-footer').fadeIn(140);
                        // Mist.backendsController.forEach(function(backend) {
                        //    backend.machines.forEach(function(machine) {
                        //        if (machine.selected && Mist.machine != machine) {
                        //            Mist.set('user', user);
                        //        }
                        //    });
                        //});
                    } else {
                        $('#users .users-footer').fadeOut(200);
                        Mist.set('user', null);
                    }
                });

            }.observes('user.selected'),

            userClick: function(){
                Mist.set('user', this.user);
            }
        });
    }
);
