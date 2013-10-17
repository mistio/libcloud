define('app/views/user_search', [
    'text!app/templates/user_search.html','ember'],
    /**
     *
     * User Search View
     *
     * @returns Class
     */
    function(user_search_html) {
        return Ember.View.extend({
            
            tagName: false,
            
            template: Ember.Handlebars.compile(user_search_html),
            
            searchProgressObserver: function() {
                var progress = Mist.userSearchController.searchProgress;
                $('#progress-bar').val(progress);
                $('#progress-bar').slider('refresh');
                if (progress + 1 == Mist.usersController.content.length) {
                    Mist.userSearchController.endSearch();
                }
            }.observes('Mist.userSearchController.searchProgress'),
            
            searchClicked: function() {
                Mist.userSearchController.startSearch();
            },
            
            stopClicked: function() {
                Mist.userSearchController.cancelSearch();
            }
        });
    }
);
