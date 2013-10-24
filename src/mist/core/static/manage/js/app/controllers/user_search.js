define('app/controllers/user_search', [
    'ember'
    ],
    /**
     * User Search Controller
     *
     * @returns Class
     */
    function() {
        return Ember.ArrayController.extend({
            
            searchTerm: null,
            searchResults: null,
            searchProgress: null,
            pendingSearchCancelation: false,
            
            startSearch: function() {
                this.set('searchProgress', 0);
                this.set('searchResults', new Array());
                this.set('pendingSearchCancelation', false);
                
                $('#search-start').addClass('ui-disabled');
                $('#search-stop').removeClass('ui-disabled');
                $('.progress-bar').fadeIn(500);
                $('#progress-bar').attr('max', Mist.usersController.content.length - 1);
                
                var chunkSize;
                var usersLength = Mist.usersController.content.length;
                
                if (usersLength < 50) {
                    chunkSize = 5;
                }
                else if (usersLength < 100) {
                    chunkSize = 20;
                } else if (usersLength < 500) {
                    chunkSize = 30;
                } else if (usersLength < 1000) {
                    chunkSize = 50;
                } else {
                    chunkSize = 100;
                }
                
                this.partialUserSearch(this.searchTerm, 0, chunkSize);
            },
            
            cancelSearch: function() {
                this.set('pendingSearchCancelation', true);
            },
            
            endSearch: function() {
                this.set('searchProgress', 0);
                this.set('pendingSearchCancelation', false);

                $('.progress-bar').fadeOut(100);
                $('#search-start').removeClass('ui-disabled');
                $('#search-stop').addClass('ui-disabled');
                
                Mist.set('renderedUsers', this.searchResults);
                
                Ember.run.next(function(){
                    $('#users-list').listview('refresh');
                    $('.list-item').trigger('create');
                });
            },

            partialUserSearch: function(term, startIndex, usersChunkLength) {
                if (this.pendingSearchCancelation || startIndex >= Mist.usersController.content.length) {
                    this.endSearch();
                    return;
                }
                
                var that = this;
                Ember.run.later(function() {
                    var usersLength = Mist.usersController.content.length;

                    for (var i = startIndex, count = 0; i < usersLength && count < usersChunkLength; i++, count++) {
                        
                        if (Mist.usersController.content[i].email.indexOf(term) > -1) {
                            /*
                             * TODO: Write some filters here
                             */
                            that.searchResults.push(Mist.usersController.content[i]);
                        }
                    }
                    // Update progress
                    that.set('searchProgress', startIndex + usersChunkLength - 1);
                    // Call self for next chunk of users
                    that.partialUserSearch(term, startIndex + usersChunkLength, usersChunkLength);
                }, 200);
            }
        });
    }
);
