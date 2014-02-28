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
        }.observes('Mist.userSearchController.maxSearchProgress'),



        /*
        didInsertElement: function() {
            $(window).on('scroll', this.didScroll);
        },

        willDestroyElement: function() {
        	$(window).off('scroll');
			},

        userClick: function(){
            Mist.set('user', user);
        },

        deleteUser: function(){
            var users = this.getSelectedUsers();
            var plural = false;

            if(users.length == 0){
                return;
            } else if(users.length > 1){
                plural = true;
            }

            Mist.confirmationController.set("title", 'Delete user' + (plural ? 's' : ''));
            var names = '';

            users.forEach(function(user){
                names = names + ' ' + user.email;
            });
            Mist.confirmationController.set("text", 'Are you sure you want to delete' + names + '?');
            Mist.confirmationController.set("callback", function(){
                users.forEach(function(user){
                    user.delete_user();
                });
                window.history.go(-1);
            });
            Mist.confirmationController.set("fromDialog", true);
            Mist.confirmationController.show();
        },

        changeStatus: function(){
            var users = this.getSelectedUsers();
            $.mobile.changePage('#dialog-change-status');
        },

        getSelectedUsers: function(){
            var users = new Array();

            Mist.usersController.forEach(function(user){
                    if(user.selected){
                        users.push(user);
                    }
            });

            return users;
        },

        didScroll: function() {
            if ($('#users-list').attr('class')) { // Disables scrolling event on other views
                info('hi');
            	if (Mist.isScrolledToBottom()) {
            		var items = Mist.usersController.content;
            		var counter = 0;
            		for (var i=0; i < items.length; i ++){
            			if (Mist.renderedUsers.indexOf(items[i])== -1 && counter < 10) {
            				Mist.renderedUsers.pushObject(items[i]);
            				Ember.run.next(function() {
            				    try{
            				    	$('#users-list').listview('refresh');
            				    	$('.list-item').trigger('create');
            				    } catch (e) {}
            				});
            				counter ++;
            			}
            		}
            	}
        	}
        }
        */
    });
}
);
