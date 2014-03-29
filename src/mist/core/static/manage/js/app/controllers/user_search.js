define('app/controllers/user_search', ['ember'],
    //
    //  User Search Controller
    //
    //  @returns Class
    //
    function () {

        'use strict';

        return Ember.ArrayController.extend(Ember.Evented, {


            //
            //
            //  Properties
            //
            //


            searchTerm: null,
            isSearching: null,
            searchResults: null,
            pendingSearchCancelation: null,


            //
            //
            //  Methods
            //
            //


            scheduleNewSearch: function () {

                var that = this;
                this.cancelSearch(function () {
                    that.search();
                });
            },


            cancelSearch: function (callback) {

                this.trigger('beforeSearchCancel');

                if (this.isSearching) {
                    var that = this;
                    this.set('pendingSearchCancelation', function () {
                        that.set('pendingSearchCancelation', null);
                        that.trigger('onSearchCancel');
                        if (callback) callback();
                    });
                } else {
                    if (callback) callback();
                }
            },


            search: function () {

                if (!this.searchTerm) {
                    this.set('searchResults', []);
                    this.trigger('onSearchEnd');
                    return;
                }

                this.set('isSearching', true);
                this.set('searchResults', []);
                this.trigger('onSearchStart', this.searchTerm);

                var chunkSize = Math.ceil(Mist.usersController.content.length / 10);
                this.recursiveChunkSearch(this.searchTerm.toLowerCase(), 0, chunkSize);
            },


            endSearch: function () {

                this.set('isSearching', false);

                if (this.pendingSearchCancelation) {
                    this.pendingSearchCancelation();
                } else {
                    this.trigger('onSearchEnd');
                }
            },


            recursiveChunkSearch: function (term, startIndex, chunkLength) {

                Ember.run.later(this, function () {

                    var users = Mist.usersController.content;
                    var usersLength = users.length;

                    if (this.pendingSearchCancelation || startIndex >= usersLength) {
                        this.endSearch();
                        return;
                    }

                    for (var i = startIndex, count = 0; i < usersLength && count < chunkLength; i++,
                        count++) {
                        if (users[i].email.toLowerCase().indexOf(term) > -1 ||
                            users[i].last_name.toLowerCase().indexOf(term) > -1 ||
                            users[i].first_name.toLowerCase().indexOf(term) > -1) {
                            this.searchResults.pushObject(users[i]);
                        }
                    }

                    this.recursiveChunkSearch(term, startIndex + chunkLength, chunkLength);

                }, 60);
            },


            //
            //
            //  Observers
            //
            //


            searchTermObserver: function () {
                Ember.run.once(this, 'scheduleNewSearch');
            }.observes('searchTerm')
        });
    }
);
