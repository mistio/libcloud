define('app/views/feedback', [
    'text!app/templates/feedback.html', 'ember'],
    /**
     *
     * Feedback page
     *
     * @returns Class
     */
    function(feedback_html) {
        return Ember.View.extend({
            gravatarURL: 'https://www.gravatar.com/avatar/'+md5(EMAIL)+'?d=blank&s=40',
            email: EMAIL,
            name: NAME,
            country: COUNTRY,
            number_of_people: NUMBER_OF_PEOPLE,
            number_of_servers: NUMBER_OF_SERVERS,
            name: NAME,
            company_name: COMPANY_NAME,
            logout: true,

            didInsertElement: function() {
                setTimeout(function(){
                    $('#feedback-dialog').popup();
                    $('#feedback-dialog').popup('open');
                }, '1000');
            },

            nextPage: function() {
                $('#page-one').hide();
                $('#page-two').show();
            },

            prevPage: function() {
                $('#page-one').show();
                $('#page-two').hide();
            },

            template: Ember.Handlebars.compile(feedback_html)
        });
    }
);
