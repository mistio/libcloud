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
            country: COUNTRY,
            number_of_people: NUMBER_OF_PEOPLE,
            number_of_servers: NUMBER_OF_SERVERS,
            firstName: FIRST_NAME,
            lastName: LAST_NAME,
            company_name: COMPANY_NAME,
            logout: true,

            didInsertElement: function() {
                setTimeout(function(){
                    $('#feedback-dialog').popup();
                    $('#feedback-dialog').popup('open');
                }, '1000');
                if (COUNTRY) {
                    $('#details-country').val(COUNTRY);
                }
                if (NUMBER_OF_PEOPLE) {
                    $('#details-number_of_people').val(NUMBER_OF_PEOPLE);
                }
                if (NUMBER_OF_SERVERS) {
                    $('#details-number_of_servers').val(NUMBER_OF_SERVERS);
                }
            },

            nextPage: function() {
                $('#page-one').hide();
                $('#page-two').show();
                $('#page-no').text('(Page 2 of 2)');
            },

            prevPage: function() {
                $('#page-one').show();
                $('#page-two').hide();
                $('#page-no').text('(Page 1 of 2)');
            },

            sendFeedback: function(){
                $('#details-first-name-required').hide();
                $('#details-last-name-required').hide();
                $('#details-company-required').hide();
                $('#details-country-required').hide();
                $('#details-number_of_people-required').hide();
                $('#details-number_of_servers-required').hide();
                                
                if ($('#details-user-first-name').val() && $('#details-user-last-name').val() && $('#details-company-name').val() && $('#details-country').val() && $('#details-number_of_people').val() && $('#details-number_of_servers').val()) {
                    $('#feedback-dialog .ajax-loader').show();
                    $('#send-feedback').addClass('ui-disabled');
                    var payload = {
                        "action": 'update_details', 
                        "first_name": $('#details-user-first-name').val(),
                        "last_name": $('#details-user-last-name').val(),
                        "company_name": $('#details-company-name').val(),
                        "country": $('#details-country').val(),                        
                        "number_of_servers": $('#details-number_of_servers').val(),
                        "number_of_people": $('#details-number_of_people').val(),
                        "features_liked": $('#details-features-liked').val(),
                        "features_improve": $('#details-features-improve').val(),
                        "features_implement": $('#details-features-implement').val(),
                    };
                    $.ajax({
                        url: '/account',
                        type: "POST",
                        dataType: "json",
                        headers: { "cache-control": "no-cache" },
                        data: JSON.stringify(payload),
                        success: function(result) {
                            $('#feedback-dialog .ajax-loader').hide();
                            $('#send-feedback').removeClass('ui-disabled');
                            $('#feedback-dialog').popup('close');
                            window.location.replace("/");
                        },
                        error: function(jqXHR, textstate, errorThrown){
                            Mist.notificationController.notify('Error: ' + jqXHR['responseText']);
                            $('#feedback-dialog .ajax-loader').hide();
                            $('#send-feedback').removeClass('ui-disabled');
                        }
                    });
                } else {
                    if (!($('#details-user-first-name').val())) {
                        $('#page-one').show();
                        $('#page-two').hide();
                        $('#details-user-first-name').focus();
                        $('#details-first-name-required').show();
                    } else if (!($('#details-user-last-name').val())) {
                        $('#page-one').show();
                        $('#page-two').hide();
                        $('#details-user-last-name').focus();
                        $('#details-last-name-required').show();
                    } else if (!($('#details-company-name').val())) {
                        $('#page-one').show();
                        $('#page-two').hide();
                        $('#details-company-name').focus();
                        $('#details-company-required').show();
                    } else if (!($('#details-country').val())) {
                        $('#page-one').show();
                        $('#page-two').hide();
                        $('#details-country').focus();
                        $('#details-country-required').show();
                    } else if (!($('#details-number_of_servers').val())) {
                        $('#page-one').show();
                        $('#page-two').hide();
                        $('#details-number_of_servers').focus();
                        $('#details-number_of_servers-required').show();
                    } else if (!($('#details-number_of_people').val())) {
                        $('#page-one').show();
                        $('#page-two').hide();
                        $('#details-number_of_people').focus();
                        $('#details-number_of_people-required').show();
                    }
                }
            },

            template: Ember.Handlebars.compile(feedback_html)
        });
    }
);
