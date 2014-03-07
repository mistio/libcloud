define('app/views/user_list', ['app/views/page', 'text!app/templates/user_list.html','ember'],
/**
 *  User List View
 *
 *  @returns Class
 */
function(PageView, user_list_html) {
    return PageView.extend({

        // TODO: NEEDS MORE WORK!!!!!

        /**
         *  Properties
         */

        baseUsers: [],
        renderedUsers: [],
        template: Ember.Handlebars.compile(user_list_html),


        /**
         *
         *  Initialization
         *
         */

        load: function() {

            // Add event listeners
            Mist.usersController.on('onUserListChange', this, 'updateBaseUsers');
            Mist.userSearchController.on('onSearchEnd', this, 'updateBaseUsers');
            Mist.usersController.on('onSelectedUsersChange', this, 'updateFooter');

        }.on('didInsertElement'),


        unload: function() {

            // Remove event listeners
            Mist.usersController.off('onUserListChange', this, 'updateBaseUsers');
            Mist.userSearchController.off('onSearchEnd', this, 'updateBaseUsers');
            Mist.usersController.off('onSelectedUsersChange', this, 'updateFooter');

        }.on('willDestoryElement'),


        /**
         *
         *  Methods
         *
         */

        updateRenderedUsers: function() {
            Ember.run(this, function() {
                this.set('renderedUsers', this.baseUsers.slice(0,25));
            });
        },


        updateBaseUsers: function() {
            Ember.run(this, function() {
                var results = Mist.userSearchController.searchResults;
                if (Mist.userSearchController.searchTerm && results && results.length) {
                    info('base results');
                    this.set('baseUsers', results);
                } else {
                    info('base users');
                    this.set('baseUsers', Mist.usersController.content);
                }

                this.updateRenderedUsers();
            });
        },


        updateFooter: function () {
            switch (Mist.usersController.selectedUsers.length) {
            case 0:
                $('#user-list-page .ui-footer').slideUp();
                break;
            case 1:
                $('#user-list-page .ui-footer').slideDown().find('a').removeClass('ui-state-disabled');
                break;
            default:
                $('#user-list-page .ui-footer').slideDown().find('a').addClass('ui-state-disabled');
                break;
            }
        },


        /**
         *
         *  Actions
         *
         */

        actions: {


            deleteClicked: function() {

                var userId = Mist.usersController.selectedUsers[0].id;

                Mist.confirmationController.set('title', 'Delete user');
                Mist.confirmationController.set('text', 'Are you sure you want to delete "' + userId + '" ?');
                Mist.confirmationController.set('callback', function () {
                    Mist.usersController.deleteUser(userId);
                });
                Mist.confirmationController.show();
            },


            actionsClicked: function() {
                Mist.userActionsController.open(Mist.usersController.selectedUsers);
            }
        },


        /**
         *
         *  Observers
         *
         */

        isSearchingObserver: function() {
            if (Mist.userSearchController.isSearching) {
                $('.progress-bar').show();
            } else {
                $('.progress-bar').hide();
            }
        }.observes('Mist.userSearchController.isSearching'),


        searchProgressObserver: function() {
            $('#progress-bar').val(Mist.userSearchController.searchProgress);
            $('#progress-bar').slider('refresh');
        }.observes('Mist.userSearchController.searchProgress'),


        maxSearchProgressObserver: function() {
            $('#progress-bar').attr('max', Mist.userSearchController.maxSearchProgress);
            $('#progress-bar').slider('refresh');
        }.observes('Mist.userSearchController.maxSearchProgress')
    });
}
);
