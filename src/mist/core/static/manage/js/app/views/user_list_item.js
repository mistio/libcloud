define('app/views/user_list_item', ['app/views/list_item', 'text!app/templates/user_list_item.html','ember'],
    /**
     *  User List Item
     *
     *  @returns Class
     */
    function(ListItemView, user_list_item_html) {
        return ListItemView.extend({

            user: null,
            template: Ember.Handlebars.compile(user_list_item_html)

/*
            userSelected: function(){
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
            */
        });
    }
);
