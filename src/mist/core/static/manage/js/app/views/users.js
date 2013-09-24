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
            
            template: Ember.Handlebars.compile(users_html),

            init: function() {
                this._super();
                // cannot have template in home.pt as pt complains
                //this.set('template', Ember.Handlebars.compile(users_html)); 
                var that = this;
                $(document).ready(function (){
                	warn(12);
	                Ember.run.next(function(){
						$('.ui-input-search input').on('keyup', function() {
							warn(10);
						});//that.filterUsers);
						//add this $('ul#images-list li.node:visible').length	        
		            });
	            });               
                $(window).bind('scroll', this.didScroll);
                $(window).on('keydown', function() {
                    if (window.location.hash == '#users') {
                        console.log('test');
                        that.filterUsers();
                    }
                });
            },
            
            didInsertElement: function() {
            	warn('die');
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
            
            didScroll: function(){
            	if (Mist.isScrolledToBottom) {
            		var items = Mist.usersController.content;
            		var counter = 0;
            		for (var i=0; i < items.length; i ++){
            			if (Mist.renderedUsers.indexOf(items[i])== -1 && counter < 10){
            				Mist.renderedUsers.pushObject(items[i]);
            				Ember.run.next(function(){
            				    	$('#users-list').listview('refresh');
            				    	$('.list-item').trigger('create');
            				});
            				counter ++;
            			}
            		}
            	}
            },
            
            filterUsers: function(){
            	var term = $('.ui-input-search input').val();
            	for (var i =0; i < Mist.usersController.content.length; i++){
            		if (Mist.renderedUsers.indexOf(Mist.usersController.content[i]) == -1 && Mist.usersController.content[0].email.indexOf(term) > -1){
            			Mist.renderedUsers.unshiftObject(Mist.usersController.content[i]);

            		}
            	}
				Ember.run.next(function(){
				    	$('#users-list').listview('refresh');
				    	$('.list-item').trigger('create');
				});
            },
        });
    }
);
