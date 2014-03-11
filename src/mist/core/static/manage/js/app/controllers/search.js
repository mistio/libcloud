define('app/controllers/search', ['ember'],
    //
    //  Search Controller
    //
    //  @returns Class
    //
    function () {

        'use strict';

        return Ember.Object.extend(Ember.Evented, {


            //
            //
            //  Properties
            //
            //


            baseList: [],          // Contains items to be searched
            defaultList: [],       // Contains items to be shown when searchTerm is empty
            resultsList: [],       // Contains search results
            renderedList: [],      // Contians items from searchList

            searchTerm: null,
            searchAttributes: [],  // List items' attributes in which to search for the searchTerm

            isSearching: null,
            searchProgress: null,
            maxSearchProgress: null,
            pendingSearchCancelation: null,


            //
            //
            //  Initialization
            //
            //



            //
            //
            //  Methods
            //
            //


            scheduleNewSearch: function () {

                if (this.isSearching) {
                    this.cancelSearch(function () {
                        search();
                    });
                } else {
                    search();
                }
            }


            cancelSearch: function (callback) {

                if (this.isSearching) {

                    var that = this;

                    this.set('pendingSearchCancelation', function () {

                        that.set('pendingSearchCancelation', false);

                        if (callback instanceof Function)
                            callback();
                    });

                } else {

                    if (callback instanceof Function)
                        callback();
                }
            },


            search: function () {

                var searchTerm = this.searchTerm.toLowerCase();

                if (!searchTerm.length) {
                    this.set('baseList', this.defaultList);
                    return;
                }

                // Set up properties
                this.set('isSearching', true);
                this.set('searchResults', []);
                this.set('searchProgress', 0);
                this.set('maxSearchProgress', this.baseList.content.length);

                this.trigger('onSearchStart', searchTerm);

                this.recursiveChunkSearch(searchTerm, 0, Math.ceil(this.maxSearchProgress / 10));
            },


            recursiveChunkSearch: function(term, startIndex, chunkLength) {

                Ember.run.later(this, function() {

                    var items = this.baseList;

                    if (this.pendingSearchCancelation || startIndex >= items.length) {
                        this.endSearch();
                        return;
                    }

                    // Search
                    for (var i = startIndex, count = 0; i < items.length && count < chunkLength; i++, count++) {

                        for ( attr in this.searchAttributes ) {

                            if (items[i][attr].toLowerCase().indexOf(term) > -1)

                                this.searchResults.pushObject(items[i]);
                        }
                    }

                    // Update progress
                    this.set('searchProgress', startIndex + chunkLength - 1);

                    this.trigger('onSearchProgressChange');

                    // Call self for next chunk of items
                    this.recursiveChunkSearch(term, startIndex + chunkLength, chunkLength);

                }, 100);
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
            },


            //
            //
            //  Observers
            //
            //


            searchTermObserver: function () {
                Ember.run.once(this, 'scheduleNewSearch');
            }.observes('searchTerm'),


        });
    }
);
