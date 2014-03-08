define('app/views/user_list_item', ['app/views/list_item', 'text!app/templates/user_list_item.html', 'ember'],
    //
    //  User List Item
    //
    //  @returns Class
    //
    function (ListItemView, user_list_item_html) {

        'use strict';

        return ListItemView.extend({


            //
            //
            //  Properties
            //
            //


            user: null,
            template: Ember.Handlebars.compile(user_list_item_html),


            //
            //
            //  Methods
            //
            //


            updateCheckbox: function () {
                Ember.run.next(this, function () {
                    $('#' + this.elementId + ' input').checkboxradio('refresh');
                });
            },


            //
            //
            //  Observers
            //
            //


            userSelectedObserver: function () {
                Ember.run.once(this, 'updateCheckbox');
            }.observes('user.selected')
        });
    }
);
