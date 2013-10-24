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

            hostedOther: function() {
                if ($('#hosted-other').prop('disabled')) {
                    $('#hosted-other').textinput('enable');
                } else {
                    $('#hosted-other').textinput('disable');
                }
            },

            discoverOther: function() {
                $('#discover-other').textinput('enable');
            },

            discoverDisableOther: function() {
                $('#discover-other').textinput('disable');
            },

            alternativeNone: function() {
                $('#alternatives-other').textinput('disable');
            },

            alternativeOther: function() {
                $('#alternatives-other').textinput('enable');
            },

            recommendedNo: function() {
                $('#recommended-yes').textinput('disable');
            },

            recommendedYes: function() {
                $('#recommended-yes').textinput('enable');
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

                    var hosted = []
                    for (var i = 0; i < $('#details-hosted input:checked').length; i++) {
                        if ($($('#details-hosted input:checked')[i]).val() != 'other') {
                            hosted.push($($('#details-hosted input:checked')[i]).val());
                        } else {
                            hosted.push($('#details-hosted #hosted-other').val());
                        }
                    }

                    if ($('#details-discover input:checked').val() == 'other') {
                        var discover = $('#discover-other').val();
                    } else {
                        var discover = $('#details-discover input:checked').val();
                    }

                    if ($('#details-alternatives input:checked').val() == 'other') {
                        var alternatives = $('#alternatives-other').val();
                    } else {
                        var alternatives = $('#details-alternatives input:checked').val();
                    }

                    if ($('#details-recommended input:checked').val() == 'yes') {
                        var recommended = $('#recommended-yes').val();
                    } else {
                        var recommended = $('#details-recommended input:checked').val();
                    }

                    var payload = {
                        "action": 'update_details', 
                        "first_name": $('#details-user-first-name').val(),
                        "last_name": $('#details-user-last-name').val(),
                        "company_name": $('#details-company-name').val(),
                        "country": $('#details-country').val(),                        
                        "number_of_servers": $('#details-number_of_servers').val(),
                        "number_of_people": $('#details-number_of_people').val(),
                        "hosted": hosted,
                        "discover": discover,
                        "no_longer": $('#details-no-longer input:checked').val(),
                        "no_longer_reason": $('#details-no-longer #no-longer-other').val(),
                        "alternatives": alternatives,
                        "benefit": $('#details-benefit').val(),
                        "recommended": recommended,
                        "type_of_person": $('#details-type-of-person').val(),
                        "improve": $('#details-improve').val(),
                        "follow_up": $('#details-follow-up').val(),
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
