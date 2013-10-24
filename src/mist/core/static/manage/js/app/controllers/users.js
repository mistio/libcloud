define('app/controllers/users', [
    'app/models/user',
    'ember'
    ],
    /**
     * Users controller
     *
     * @returns Class
     */
    function(User) {
        return Ember.ArrayController.extend({
            content: [],
            userCount: 0,
            state: "waiting",

            getUserCount: function(){
                this.set('userCount', this.content.length);
            },

            inviteUsers: function(emails){
                $('#invitation-dialog .ajax-loader').fadeIn(200);
                console.log('Inviting users ', emails);

                var payload = { 'emails':emails };

                var that = this;
                $.ajax({
                    url: 'invitation',
                    type: 'POST',
                    headers: { "cache-control": "no-cache" },
                    contentType: 'application/json',
                    data: JSON.stringify(payload),
                    dataType: 'json',
                    success: function(data) {
                        info('Succesfully invited ', emails);
                        $('#invitation-dialog .ajax-loader').hide();
                        window.history.go(-1);
                    },
                    error: function(jqXHR, textstate, errorThrown) {
                        error(textstate, errorThrown, 'when inviting users');
                        $('#invitation-dialog .ajax-loader').hide();
                    }
                });
            },

            init: function() {
                this._super();

                var that = this;

                //Ember.run.next(function(){
                    $.getJSON('/users', function(data) {
                        data.forEach(function(item){
                            that.pushObject(User.create(item));
                        });
                        var content = new Array ();
	                        if (Mist.usersController.content.length > 30) {
	                        
	                        for (var i =0; i <30; i++) {
	                        	content.push(Mist.usersController.content[i]);
	                        }
	                        Mist.set('renderedUsers', content);
                        }else {
                        	for (var i=0; i<Mist.usersController.content.length;i++){
	                        	content.push(Mist.usersController.content[i]);                        		
                        	}
                        	Mist.set('renderedUsers', content);
                        }
                    }).error(function() {
                        error(textstate, errorThrown, 'when loading users');
                    //});
                    /*
                    Ember.run.next(function(){
                        try {
                            $('#home-menu').listview('refresh');
                        } catch(e) { $('#home-menu').listview(); }
                    });*/
                });
            }
        });
    }
);
