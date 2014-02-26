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

            searchTerm: null,
            isSearching: null,
            searchResults: null,
            searchProgress: null,
            maxSearchProgress: null,
            pendingSearchCancelation: false,


            /**
             *
             *  Methods
             *
             */

            newSearch: function() {

                var that = this;
                this.cancelSearch(function() {
                    that.startSearch();
                });
            },


            startSearch: function() {

                if (!this.searchTerm) {
                    this.trigger('onSearchEnd');
                    this.set('searchResults', []);
                    return;
                }

                // Trigger before search start event
                this.trigger('beforeSearchStart', this.searchTerm);

                // Set up properties
                this.set('isSearching', true);
                this.set('searchResults', []);
                this.set('searchProgress', 0);
                this.set('maxSearchProgress', Mist.usersController.content.length);

                // Trigger on search start event
                this.trigger('onSearchStart', this.searchTerm);

                // Start searching
                this.recursiveChunkSearch(this.searchTerm.toLowerCase(), 0, Math.ceil(this.maxSearchProgress / 10));
            },


            cancelSearch: function(callback) {

                // Trigger cancel request event
                this.trigger('onSearchCancelRequest');

                var that = this;
                if (this.isSearching) {
                    this.set('pendingSearchCancelation', function() {
                        // Trigger on search cancel
                        that.trigger('onSearchCancel');
                        // Call cancelation callback
                        if (callback) callback();
                    });
                } else {
                    // Call cancelation callback
                    if (callback) callback();
                }
            },


            endSearch: function() {

                // Trigger search end events
                this.trigger('onSearchEnd');

                // Clear properties
                this.set('isSearching', false);
                this.set('searchProgress', 0);

                // Call cancelation callback
                if (this.pendingSearchCancelation) {
                    this.pendingSearchCancelation();
                }

                this.set('pendingSearchCancelation', null);
            },


            recursiveChunkSearch: function(term, startIndex, usersChunkLength) {

                Ember.run.later(this, function() {

                    // Cache users
                    var users = Mist.usersController.content;
                    var usersLength = users.length;

                    if (this.pendingSearchCancelation || startIndex >= usersLength) {
                        this.endSearch();
                        return;
                    }

                    // Search users
                    for (var i = startIndex, count = 0; i < usersLength && count < usersChunkLength; i++, count++) {
                        if (users[i].email.toLowerCase().indexOf(term) > -1 ||
                            users[i].last_name.toLowerCase().indexOf(term) > -1 ||
                            users[i].first_name.toLowerCase().indexOf(term) > -1 ) {
                                this.searchResults.pushObject(users[i]);
                        }
                    }

                    // Update progress
                    this.set('searchProgress', startIndex + usersChunkLength - 1);

                    // Trigger progress update event
                    this.trigger('onSearchProgressUpdate');

                    // Call self for next chunk of users
                    this.recursiveChunkSearch(term, startIndex + usersChunkLength, usersChunkLength);
                }, 150);
            },


            /**
             *
             *  Observers
             *
             */

            searchTermObserver: function() {
                Ember.run.once(this, 'newSearch');
            }.observes('searchTerm')
        });
    }
);
