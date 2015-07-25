define('app/views/user_list_item', ['app/views/list_item'],
    //
    //  User List Item
    //
    //  @returns Class
    //
    function (ListItemView) {

        'use strict';

        return ListItemView.extend({


            //
            //
            //  Properties
            //
            //

            templateName: 'user_list_item',
            user: null,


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
