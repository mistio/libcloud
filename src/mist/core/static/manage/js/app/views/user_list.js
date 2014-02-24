define('app/views/user_list', ['app/views/page', 'text!app/templates/user_list.html','ember'],
    /**
     *  User List View
     *
     *  @returns Class
     */
    function(PageView, user_list_html) {
        return PageView.extend({

            searchMode: false,
            template: Ember.Handlebars.compile(user_list_html),


            searchProgressObserver: function() {
                var progress = Mist.userSearchController.searchProgress;
                $('#progress-bar').val(progress);
                $('#progress-bar').slider('refresh');
                if (progress + 1 == Mist.usersController.content.length) {
                    Mist.userSearchController.endSearch();
                }
            }.observes('Mist.userSearchController.searchProgress'),
            /*
            flipSearchMode: function(mode) {
                mode = this.searchMode;
                this.set('searchMode', !mode);
                if (!mode) {
                    $('#search-users').fadeIn(500); 
                } else {
                    $('#search-users').fadeOut(500); 
                }
                Ember.run.next(function() {
                    $('.flip-search-button').parent().trigger('create');
                });
            },
            
            didInsertElement: function() {
                $(window).on('scroll', this.didScroll);
            },

            willDestroyElement: function(){
            	$(window).off('scroll');
   			},

            userClick: function(){
                Mist.set('user', user);
            },

            inviteUsers: function(){
                $.mobile.changePage('#invitation-dialog');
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
