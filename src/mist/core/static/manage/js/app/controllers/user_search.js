define('app/controllers/user_search', ['ember'],
    /**
     *  User Search Controller
     *
     *  @returns Class
     */
    function() {
        return Ember.ArrayController.extend(Ember.Evented, {

            /**
             *
             *  Properties
             *
             */

            isSearching: null,
            searchTerm: null,
            searchResults: null,
            searchProgress: null,
            endSearchCallback: null,
            pendingSearchCancelation: false,


            newSearch: function() {

                this.trigger('onNewSearch');

                var that = this;
                this.cancelSearch(function() {
                    that.startSearch();
                });
            },

            startSearch: function() {

                this.set('isSearching', true);
                this.set('searchResults', []);

                if (!this.searchTerm.length) {
                    this.set('isSearching', false);
                    this.set('searchProgress', 0);

                    $('.progress-bar').fadeOut(100);
                    return;
                }

                this.set('searchProgress', 0);
                $('.progress-bar').fadeIn(1);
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
            
            cancelSearch: function(callback) {

                if (this.isSearching) {
                    this.set('pendingSearchCancelation', callback ? callback : function() {});
                } else {
                    if (callback) callback();
                }
            },
            
            endSearch: function() {

                this.set('isSearching', false);
                this.set('searchProgress', 0);

                $('.progress-bar').fadeOut(1);

                if (this.pendingSearchCancelation) {
                    this.pendingSearchCancelation();
                }

                this.set('pendingSearchCancelation', null);
            },

            partialUserSearch: function(term, startIndex, usersChunkLength) {
                
                var that = this;
                Ember.run.later(function() {

                    if (that.pendingSearchCancelation || startIndex >= Mist.usersController.content.length) {
                        that.endSearch();
                        return;
                    }

                    var usersLength = Mist.usersController.content.length;

                    for (var i = startIndex, count = 0; i < usersLength && count < usersChunkLength; i++, count++) {
                        
                        if (Mist.usersController.content[i].email.indexOf(term) > -1) {
                            /*
                             * TODO: Write some filters here
                             */
                            that.searchResults.pushObject(Mist.usersController.content[i]);
                        }
                    }
                    // Update progress
                    that.set('searchProgress', startIndex + usersChunkLength - 1);
                    // Call self for next chunk of users
                    that.partialUserSearch(term, startIndex + usersChunkLength, usersChunkLength);
                }, 100);
            },


            searchTermObserver: function() {
                Ember.run.once(this, 'newSearch');
            }.observes('searchTerm')
        });
    }
);
