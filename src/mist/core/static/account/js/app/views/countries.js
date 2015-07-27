define('app/views/countries', ['app/views/templated'],
    /**
     * Private Key Dialog dialog
     *
     * @returns Class
     */
    function(TemplatedView) {
        return App.CountriesView = TemplatedView.extend({
            templateName: 'countries'
        });
    }
);
