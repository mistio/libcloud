$(document).bind('pageinit', function() {

    if (window.location.hash == '#thankyou' || window.location.hash == '#badkey'
        || window.location.hash == 'pwreset') {
        $.mobile.changePage(window.location.hash);
    }

    // get the window width and set the proper iframe size
    var windowWidth = $(window).width();
    var iframeWidth, iframeHeight;
    if (windowWidth > 991) {
        iframeWidth = 560;
        iframeHeight = 340;
    } else if (windowWidth > 767) {
        iframeWidth = 400;
        iframeHeight = 225;
    } else if (windowWidth > 479) {
        iframeWidth = 455;
        iframeHeight = 256;
    } else {
        iframeWidth = 320;
        iframeHeight = 180;
    }

    // Prevent jqm page changes when clicking on pricing link and back
    $('a#pricing-link').on('click', function() {
       window.location.href = 'pricing';
       return false;
    });

    $('#header a.header-title').on('click', function(){
       window.location.href = '/';
       return false;
    });

    var videoDiv = '<div style="margin: 0 auto; width:' + iframeWidth + '"><iframe width="' + iframeWidth + '" ' +
                   'height="' + iframeHeight + '" ' +
                   'src="https://www.youtube-nocookie.com/embed/NZbpz1_sNQ8?rel=0&autoplay=1&vq=large" frameborder="0" allowfullscreen></iframe></div>';

    $('#screencast-link').on('click', function(){
       $('.screencast').html(videoDiv);
    });

    var social = '  <div class="social-element facebook">\
                        <iframe src="//www.facebook.com/plugins/like.php?href=https%3A%2F%2Fmist.io&amp;send=false&amp;locale=en_US&amp;layout=button_count&amp;width=80&amp;show_faces=false&amp;action=like&amp;colorscheme=light&amp;font&amp;height=21&amp;appId=244389465619852" scrolling="no" frameborder="0" style="border:none; overflow:hidden; width:80px; height:21px;" allowTransparency="true"></iframe>\
                    </div>\
                    <div class="social-element gplus">\
                        <!-- Place this tag where you want the +1 button to render -->\
                        <g:plusone size="medium" href="http://mist.io"></g:plusone>\
                        <!-- Place this render call where appropriate -->\
                        <script type="text/javascript">\
                          (function() {\
                            var po = document.createElement("script"); po.type = "text/javascript"; po.async = true;\
                            po.src = "https://apis.google.com/js/plusone.js";\
                            var s = document.getElementsByTagName("script")[0]; s.parentNode.insertBefore(po, s);\
                          })();\
                        </script>\
                    </div>\
                    ';
    var social_shown = false;
    $(document).scroll(function() {

        if (!$('#providers').length) {

            // Prevents the following code from running in pricing page
            return;
        }

        var target = $('#providers').offset().top-$(window).height();
        if (target > 0 && $(window).scrollTop() >= target && !social_shown) {
            $('.footer-social').html(social);
            $('#tumblr-content').html('<script type="text/javascript" src="/core/tumblrBadge-1.1.js"></script>');
            $('.footer-tweet').html('<a class="twitter-timeline" data-chrome="nofooter" width="300" height="300" data-dnt="true" href="https://twitter.com/mist_io"  data-widget-id="318318483739918336">Tweets by @mist_io</a><script>!function(d,s,id){var js,fjs=d.getElementsByTagName(s)[0];if(!d.getElementById(id)){js=d.createElement(s);js.id=id;js.src="//platform.twitter.com/widgets.js";fjs.parentNode.insertBefore(js,fjs);}}(document,"script","twitter-wjs");</script><div id="tweet-icon"></div>');
            social_shown = true;
        }
    });
});


$(document).ready(function() {

    /*----------------------------------------------------------------------------------------------------*
     *  PROMOS
     *
     *  Check if there is a promo hash in
     *  the url and get if from the server
     *
     *  Skip the proccess if user is on the
     *  pricing page (means he has visited
     *  splash page with promo_url beforehand)
     */

    var promoUrlToken = null;

    if (window.location.href.indexOf('pricing') < 0) {
        try {
            promoUrlToken = PROMO_TOKEN; // Code crashes here if PROMO_TOKEN doesn't exist. That's why it's in a try/catch
            $.ajax({
                type: 'GET',
                url: '/promo_codes/' + promoUrlToken,
                headers: {'cache-control': 'no-cache'},
                success: function(data) {
                    // Store promo to pass it around the page
                    sessionStorage.setItem('promo', JSON.stringify(data));
                    updateSignUpButtons(data);
                }
            });
        } catch (e) {}
    }

    // Check if promo code exists in session
    // (occurs when user visits splash page from pricing page)
    var promo = JSON.parse(sessionStorage.getItem('promo'));
    if (promo) {
        promoUrlToken = promo.urlToken;
        updateSignUpButtons(promo);
    }

    function updateSignUpButtons(promo) {
        var newText = 'Sign Up With ' + promo.discount + '% Off';
        $('#top-signup-button').text(newText);
        $('#header-sections a').eq(0).text(newText);
        $('#pricing-signup-button').text(newText);
    }



    /* Signup Popup
    -----------------------------------------------------------------------------------------------------------*/


    /**
     *  Function: clearSignupFormData
     *  
     *  Clears all input fields on the signup form
     */
    function clearSignupFormData() {
        $('#signup-name').val('');
        $('#signup-email').val('');
    }


    /**
     *  Function: validateSignupFormData
     *  
     *  Checks whether the user has filled in the required
     *  fields on the signup form. If everything is ok, the
     *  "Sign Up" button gets enabled, else, it gets disabled.
     */
    function validateSignupFormData() {

        // Get values from required fields
        var name = $('#signup-name').val();
        var email = $('#signup-email').val();

        // Check that everything is ok
        if (validateEmail(email) && name) {
            $('#signup-button').removeClass('ui-state-disabled');
        } else {
            $('#signup-button').addClass('ui-state-disabled');
        }
    }


    /**
     *  Popup open event handler
     *  §
     *  Clears information on signup form and notifies
     *  us about someone trying to register
     */
    $('#signup').on('popupafteropen', function() {

        clearSignupFormData();
        validateSignupFormData();

        // google analytics, fire tracking event
        _gaq.push(['_trackEvent', 'Register', 'Open']);
    });


    /**
     *  Popup close event handler
     *  
     *  Clears information on signup form and notifies
     *  us about our failure to get a potential customer
     */
    $('#signup').on('popupafterclose', function() {

        clearSignupFormData();

        // google analytics, fire tracking event
        _gaq.push(['_trackEvent', 'Register', 'Close']);
    });


    /**
     *  Input field event handler
     *  
     *  Calls validateSignupFormData uppon input change
     */
    $(document).on('keyup change click', '#signup input', function() {
        validateSignupFormData();
    });


    /**
     *  ToS buttons event handler
     *  
     *  Shows/Hides terms of services
     */
    $('.signup-tos-btn').click(function () {

        // Check if signup form is hidden
        if ($('#signup-form').css('display') == 'none') {

            // Show ToS and hide signup form
            $('#signup-form').show();
            $('#signup-tos').hide();

            // google analytics, fire tracking event
            _gaq.push(['_trackEvent', 'Register', 'OpenTOS']);
        } else {

            // Show signup form and hide ToS
            $('#signup-tos').show();
            $('#signup-form').hide();

            // google analytics, fire tracking event
            _gaq.push(['_trackEvent', 'Register', 'CloseTOS']);
        }
    });


    /**
     *  Signup button event handler
     *  
     *  Sends ajax call to register new user
     */
    $('#signup-button').click(function() {

        // Get registration information
        var name = $('#signup-name').val();
        var email = $('#signup-email').val();

        // Disable fields on signup form and show loader
        $('#signup .ajax-loader').show();
        $('#signup #signup-name').addClass('ui-state-disabled');
        $('#signup #signup-email').addClass('ui-state-disabled');
        $('#signup #signup-button').addClass('ui-state-disabled');

        // Make ajax call
        $.ajax({
            url: '/register',
            type: 'POST',
            data: JSON.stringify({
                'name': name,
                'email': email,
                'token': promoUrlToken,
                'selected_plan': sessionStorage.getItem('selectedPlan'),
            }),
            success: function() {

                // Close signup popup
                $('#signup').popup('close');
                clearSignupFormData();

                // Redirect user
                setTimeout(function() {
                    $('#success-signup').popup('open');
                },300);

                // google analytics, fire tracking event
                _gaq.push(['_trackEvent', 'Register', 'Success']);
            },
            error: function(jqXHR) {

                var ajaxerror = $('#signup .ajax-error');

                // Show errors
                if (jqXHR.status == 409){
                    ajaxerror.text('Already registered!').show();
                    // google analytics, fire tracking event
                    _gaq.push(['_trackEvent', 'Register', 'Already registered']);
                } else if (jqXHR.status == 400) {
                      ajaxerror.text(jqXHR.responseText).show();
                      // google analytics, fire tracking event
                      _gaq.push(['_trackEvent', 'Register', 'Invalid email']);
                } else {
                    ajaxerror.text('Error while sending request.').show();
                    // google analytics, fire tracking event
                    _gaq.push(['_trackEvent', 'Register', 'Error']);
                }
                setTimeout(function() {
                    ajaxerror.fadeOut(200, function() {
                        ajaxerror.text('');
                    });
                }, 2000);
            },
            complete: function() {

                // Enable fields in signup form and hide loader
                $('#signup .ajax-loader').hide();
                $('#signup #signup-name').removeClass('ui-state-disabled');
                $('#signup #signup-email').removeClass('ui-state-disabled');
                $('#signup #signup-button').removeClass('ui-state-disabled');
            }
        });
    });



    /* Password Set Popup
    -----------------------------------------------------------------------------------------------------------*/


    /**
     *  Function: clearPasswordSetFormData
     *  
     *  Clears all input fields on the password set form
     */
    function clearPasswordSetFormData() {
        $('#pwset-password').val('');
        $('#pwset-confirm').val('');
    }


    /**
     *  Function: validatePasswordSetFormData
     *  
     *  Checks whether the user has filled in both input
     *  fields on the password set form. If everything is ok,
     *  the "OK" button gets enabled, else, it gets disabled.
     */
    function validatePasswordSetFormData() {

        // Get values from required fields
        var password = $('#pwset-password').val();
        var confirmPass = $('#pwset-confirm').val();

        // Check password strength
        var hasNumber = password.match(/([0-9])/);
        var hasLetter = password.match(/([a-zA-Z])/);
        var hasSpecialChar = password.match(/([!,%,&,@,#,$,^,*,?,_,~])/);

        var error = '';
        if (password.length < 6) {
            error = 'Password should contain at least 7 characters';
        } else if (!hasNumber) {
            error = 'Password should contain at least 1 number';
        } else if (!hasLetter && !hasSpecialChar) {
            error = 'Password should contain letters or special characters';
        } else if (confirmPass && (password != confirmPass)) {
            error = "Passwords don't match";
        } else {
            $('#pwset .ajax-error').hide();
            return true;
        }

        $('#pwset .ajax-error').text(error).show();
        return false;
    }


    /**
     *  Popup open event handler
     *  
     *  Clears fields on password set form and notifies
     *  us about someone trying to activate his account
     */
    $('#pwset').on('popupafteropen', function() {

        clearPasswordSetFormData();

        // google analytics, fire tracking event
        _gaq.push(['_trackEvent', 'Activation', 'Open']);
    });


    /**
     *  Popup close event handler
     *  
     *  Clears fields on password set form and notifies
     *  us about our failure to get a potential customer
     */
    $('#pwset').on('popupafterclose', function() {

        clearPasswordSetFormData();

        // google analytics, fire tracking event
        _gaq.push(['_trackEvent', 'Activation', 'Close']);
    });


    /**
     *  Password set button event handler
     *  
     *  Sends ajax call to set user's password
     */
    $('#pwset-button').click(function() {

        if (!validatePasswordSetFormData()) {
            return false;
        }

        // Get password information
        var password = $('#pwset-password').val();
        var passwordKey = document.location.search.split('?key=')[1];

        // fire Activation tracking event
        _gaq.push(['_trackEvent', 'Activation', 'Success']);

        // Disable fields on password set form and show loader
        $('#pwset .ajax-loader').fadeIn();
        $('#pwset #pwset-password').addClass('ui-state-disabled');
        $('#pwset #pwset-confirm').addClass('ui-state-disabled');
        $('#pwset #pwset-button').addClass('ui-state-disabled');

        $.ajax({
            url: '/set_password',
            type: 'POST',
            data: 'password=' + encodeURIComponent(password) + '&key=' + passwordKey,
            success: function(data) {

                sessionStorage.clear();
                sessionStorage.setItem('data', JSON.stringify(data));

                var planAllowsRedirection = true;
                var planRequiresRedirection = false;
                if (data.selectedPlan && (data.selectedPlan == 'Lite' || data.selectedPlan == 'Trial')) {
                    planAllowsRedirection = false;
                }
                if (data.selectedPlan && (data.selectedPlan != 'Lite' && data.selectedPlan != 'Trial')) {
                    planRequiresRedirection = true;
                }
                if ((data.sendToPurchase || planRequiresRedirection) && planAllowsRedirection) {
                    window.location = '/account';
                } else {
                    window.location = '/';
                }

                // google analytics, fire tracking event
                _gaq.push(['_trackEvent', 'Set password', 'Success']);
            },
            error: function(jqXHR) {

                var ajaxerror = $('#pwset .ajax-error');

                // Show errors
                if (jqXHR.status == 400){
                    ajaxerror.text('Bad request!').show();
                    // google analytics, fire tracking event
                    _gaq.push(['_trackEvent', 'Forgot', 'Bad request']);
                } else if (jqXHR.status == 405) {
                    ajaxerror.text('User not activated').show();
                    // google analytics, fire tracking event
                   _gaq.push(['_trackEvent', 'set password', 'Not activated']);
                } else {
                    ajaxerror.text('Error while sending request.').show();
                    // google analytics, fire tracking event
                    _gaq.push(['_trackEvent', 'set password', 'Error']);
                }
                setTimeout(function() {
                    ajaxerror.fadeOut(200, function() {
                        ajaxerror.text('');
                    });
                }, 2000);
            },
            complete: function() {

                // Enable fields on password set form and hide loader
                $('#pwset .ajax-loader').fadeOut();
                $('#pwset #pwset-password').removeClass('ui-state-disabled');
                $('#pwset #pwset-confirm').removeClass('ui-state-disabled');
                $('#pwset #pwset-button').removeClass('ui-state-disabled');
            }
        });
    });



    /* Sign In Popup
    -----------------------------------------------------------------------------------------------------------*/


    /**
     *  Function: clearSigninFormData
     *  
     *  Clears all input fields on the signin form
     */
    function clearSigninFormData() {
        $('#signin-email').val('');
        $('#signin-password').val('');
    }


    /**
     *  Function: validateSigninFormData
     *  
     *  Checks whether the user has filled in the required
     *  fields on the signin form. If everything is ok, the
     *  "Sign In" button gets enabled, else, it gets disabled.
     */
    function validateSigninFormData() {

        // Get values from required fields
        var email = $('#signin-email').val();
        var password = $('#signin-password').val();

        // Check that everything is ok
        if (email && password) {
            $('#signin-button').removeClass('ui-state-disabled');
        } else {
            $('#signin-button').addClass('ui-state-disabled');
        }
    }


    /**
     *  Popup open event handler
     *  
     *  Clears information on signin form and notifies
     *  us about someone trying to signin
     */
    $('#signin').on('popupafteropen', function() {

        clearSigninFormData();
        validateSigninFormData();

        // google analytics, fire tracking event
        _gaq.push(['_trackEvent', 'Signin', 'Open']);
    });


    /**
     *  Popup close event handler
     *  
     *  Clears information on signin form and notifies
     *  us about someone who closed signin
     */
    $('#signin').on('popupafterclose', function() {

        clearSigninFormData();

        // google analytics, fire tracking event
        _gaq.push(['_trackEvent', 'Register', 'Close']);
    });


    /**
     *  Input field event handler
     *  
     *  Calls validateSigninFormData uppon input change
     */
    $(document).on('keyup change click', '#signin input', function() {
        validateSigninFormData();
    });


    /**
     *  Forgot password link event handler
     *  
     *  Closes this popup and opens password reset
     *  request popup
     */
    $('#signin-forgot').click(function() {
        $('#signin').popup('close');
        setTimeout(function() {
            $('#pwreset-request').popup('open');
        }, 300);
    });


    /**
     *  Sign In button event handler
     *  
     *  Sends ajax call to sign in user
     */
    $('#signin-button').click(function() {

        // Get signin information
        var email = $('#signin-email').val();
        var service = $('#signin-service').val();
        var returnTo = $('#signin-return').val();
        var password = $('#signin-password').val();

        // Disable fields on signin form and show loader
        $('#signin .ajax-loader').fadeIn();
        $('#signin-email').addClass('ui-state-disabled');
        $('#signin-button').addClass('ui-state-disabled');
        $('#signin-password').addClass('ui-state-disabled');

        $.ajax({
            url: '/login',
            type: 'POST',
            data: JSON.stringify({
                'email': email,
                'password': password,
                'service': service,
                'return_to': returnTo
            }),
            success: function(data) {

                sessionStorage.setItem('promo', null);
                if (data.redirect) {
                    window.location = data.redirect;
                } else {
                    window.location = "/";
                }

                // google analytics, fire tracking event
                _gaq.push(['_trackEvent', 'Login', 'Success']);
            },
            error: function(jqXHR) {

                var ajaxerror = $('#signin .ajax-error');

                if (jqXHR.status == 401) {
                    ajaxerror.text('Authentication failed.').show();
                } else {
                    ajaxerror.text(jqXHR.responseText).show();
                }
                setTimeout(function() {
                    ajaxerror.fadeOut(200, function() {
                        ajaxerror.text('');
                    });
                }, 5000);

                // google analytics, fire tracking event
                _gaq.push(['_trackEvent', 'Login', 'Failure']);
            },
            complete: function() {

                // Enable fields on signin form and hide loader
                $('#signin .ajax-loader').fadeOut();
                $('#signin-email').removeClass('ui-state-disabled');
                $('#signin-button').removeClass('ui-state-disabled');
                $('#signin-password').removeClass('ui-state-disabled');
            }
        });
    });



    /* Password Reset Request Popup
    -----------------------------------------------------------------------------------------------------------*/


    /**
     *  Function: clearPasswordResetRequestFormData
     *  
     *  Clears all input fields on the password reset request form
     */
    function clearPasswordResetRequestFormData() {
        $('#pwreset-request-email').val('');
    }


    /**
     *  Function: validatePasswordResetRequestFormData
     *  
     *  Checks whether the user has filled in the email
     *  field on the password reset request form.
     */
    function validatePasswordResetRequestFormData() {

        // Get values from required fields
        var email = $('#pwreset-request-email').val();

        // Check that everything is ok
        if (validateEmail(email)) {
            $('#pwreset-request-button').removeClass('ui-state-disabled');
        } else {
            $('#pwreset-request-button').addClass('ui-state-disabled');
        }
    }


    /**
     *  Popup open event handler
     *  
     *  Clears information on passowrd reset request
     *  form and notifies us about someone trying to reset
     *  his password
     */
    $('#pwreset-request').on('popupafteropen', function() {

        clearPasswordResetRequestFormData();
        validatePasswordResetRequestFormData();

        // google analytics, fire tracking event
        _gaq.push(['_trackEvent', 'Reset password request', 'Open']);
    });


    /**
     *  Popup open event handler
     *  
     *  Clears information on passowrd reset request
     *  form and notifies us ....
     */
    $('#pwreset-request').on('popupafterclose', function() {

        clearPasswordResetRequestFormData();

        // google analytics, fire tracking event
        _gaq.push(['_trackEvent', 'Reset password request', 'Close']);
    });


    /**
     *  Input field event handler
     *  
     *  Calls validatePasswordResetRequestFormData uppon input change
     */
    $(document).on('keyup change click', '#pwreset-request input', function() {
        validatePasswordResetRequestFormData();
    });


    $('#pwreset-request-button').click(function() {

        // Get password reset request information
        var email = $('#pwreset-request-email').val();

        // Disable fields on passowrd reset request form and show loader
        $('#pwreset-request .ajax-loader').show();
        $('#pwreset-request-email').addClass('ui-state-disabled');
        $('#pwreset-request-button').addClass('ui-state-disabled');

        $.ajax({
            url: '/forgot',
            type: 'POST',
            data: JSON.stringify({
                'email': email
            }),
            success: function() {

                $('#pwreset-request').popup('close');

                setTimeout(function() {
                    $('#success-forgot').popup('open');
                }, 300);

                // google analytics, fire tracking event
                _gaq.push(['_trackEvent', 'Reset password request', 'Success']);
            },
            error: function(jqXHR, textStatus, errorThrown) {

                var ajaxerror = $('#pwreset-request .ajax-error');

                if (jqXHR.status == 400){
                    ajaxerror.text('Bad request!').show();
                    // google analytics, fire tracking event
                    _gaq.push(['_trackEvent', 'Reset password request', 'Bad request']);
                } else if (jqXHR.status == 405) {
                    ajaxerror.text('User not activated').show();
                    // google analytics, fire tracking event
                   _gaq.push(['_trackEvent', 'Reset password request', 'Not activated']);
                } else {
                    ajaxerror.text('Error while sending request.').show();
                    // google analytics, fire tracking event
                    _gaq.push(['_trackEvent', 'Reset password request', 'Error']);
                }
                setTimeout(function() {
                    ajaxerror.fadeOut(200, function() {
                        ajaxerror.text('');
                    });
                }, 2000);
            },
            complete: function() {

                // Enable fields on passowrd reset request form and hide loader
                $('#pwreset-request .ajax-loader').hide();
                $('#pwreset-request-email').removeClass('ui-state-disabled');
                $('#pwreset-request-button').removeClass('ui-state-disabled');
            }
        });
    });



    /* Password Reset Popup
    -----------------------------------------------------------------------------------------------------------*/


    /**
     *  Function: clearPasswordResetFormData
     *  
     *  Clears all input fields on the password reset form
     */
    function clearPasswordResetFormData() {
        $('#pwreset-password').val('');
        $('#pwreset-confirm').val('');
    }


    /**
     *  Function: validatePasswordResetFormData
     *  
     *  Checks whether the user has filled in both input
     *  fields on the password reset form. If everything is ok,
     *  the "OK" button gets enabled, else, it gets disabled.
     */
    function validatePasswordResetFormData() {

        // Get values from required fields
        var password = $('#pwreset-password').val();
        var confirmPass = $('#pwreset-confirm').val();

        // Check password strength
        var hasNumber = password.match(/([0-9])/);
        var hasLetter = password.match(/([a-zA-Z])/);
        var hasSpecialChar = password.match(/([!,%,&,@,#,$,^,*,?,_,~])/);

        var error = '';
        if (password.length < 6) {
            error = 'Password should contain at least 7 characters';
        } else if (!hasNumber) {
            error = 'Password should contain at least 1 number';
        } else if (!hasLetter && !hasSpecialChar) {
            error = 'Password should contain letters or special characters';
        } else if (confirmPass && (password != confirmPass)) {
            error = "Passwords don't match";
        } else {
            $('#pwreset .ajax-error').hide();
            return true;
        }

        $('#pwreset .ajax-error').text(error).show();
        return false;
    }


    /**
     *  Popup open event handler
     *  
     *  Clears fields on password reset form and notifies
     *  us about someone trying to reset his password
     */
    $('#pwreset').on('popupafteropen', function() {

        clearPasswordResetFormData();

        // google analytics, fire tracking event
        _gaq.push(['_trackEvent', 'Reset password', 'Open']);
    });


    /**
     *  Popup close event handler
     *  
     *  Clears fields on password reset form and notifies
     *  us about our failure to get a potential customer
     */
    $('#pwreset').on('popupafterclose', function() {

        clearPasswordResetFormData();

        // google analytics, fire tracking event
        _gaq.push(['_trackEvent', 'Reset password', 'Close']);
    });


    /**
     *  Password reset button event handler
     *  
     *  Sends ajax call to reset user's password
     */
    $('#pwreset-button').click(function() {

        if (!validatePasswordResetFormData()) {
            return false;
        }

        // Get password information
        var password = $('#pwreset-password').val();
        var passwordKey = document.location.search.split('?key=')[1];

        // Disable fields on password set form and show loader
        $('#pwreset .ajax-loader').show();
        $('#pwreset-password').addClass('ui-state-disabled');
        $('#pwreset-confirm').addClass('ui-state-disabled');
        $('#pwsreet-button').addClass('ui-state-disabled');

        $.ajax({
            url: '/set_password',
            type: 'POST',
            data: 'password=' + encodeURIComponent(password) + '&key=' + passwordKey,
            success: function(data) {

                $('#pwreset').popup('close');

                setTimeout(function() {
                    $('#signin').popup('open');
                }, 300);

                // google analytics, fire tracking event
                _gaq.push(['_trackEvent', 'Reset password', 'Success']);
            },
            error: function(jqXHR) {

                var ajaxerror = $('#pwset .ajax-error');

                // Show errors
                if (jqXHR.status == 400){
                    ajaxerror.text('Bad request!').show();
                    // google analytics, fire tracking event
                    _gaq.push(['_trackEvent', 'Reset password', 'Bad request']);
                } else if (jqXHR.status == 405) {
                    ajaxerror.text('User not activated').show();
                    // google analytics, fire tracking event
                   _gaq.push(['_trackEvent', 'Reset password', 'Not activated']);
                } else {
                    ajaxerror.text('Error while sending request.').show();
                    // google analytics, fire tracking event
                    _gaq.push(['_trackEvent', 'Reset password', 'Error']);
                }
                setTimeout(function() {
                    ajaxerror.fadeOut(200, function() {
                        ajaxerror.text('');
                    });
                }, 2000);
            },
            complete: function() {

                // Enable fields on password reset form and hide loader
                $('#pwreset .ajax-loader').fadeOut();
                $('#pwreset-password').removeClass('ui-state-disabled');
                $('#pwreset-confirm').removeClass('ui-state-disabled');
                $('#pwreset-button').removeClass('ui-state-disabled');
            }
        });
    });



    /* Testimonials functionality
    -----------------------------------------------------------------------------------------------------------*/


    var wrap = $('.testimonials');
    var slides = wrap.find('.testimonial');
    var active = slides.filter('.active');
    var width = wrap.width();

    var slides = $('.testimonial');
    var i = 0;

    slides.on('swipeleft', function(e) {

        if (i + 1 >= slides.length) {
            i = -1;
        }
        slides.eq(i + 1).trigger('activate');

    }).on('swiperight', function(e) {

        slides.eq(i - 1).trigger('activate');

    }).on('activate', function(e) {

        slides.eq(i).removeClass('active');
        $(e.target).addClass('active');

        // Update the active slide index
        i = slides.index(e.target);
        $('.nuggets li').removeClass('active');
        $('.nuggets li').eq(i).addClass('active');

    }).on('movestart', function(e) {

        // If the movestart heads off in a upwards or downwards
        // direction, prevent it so that the browser scrolls normally.
        if ((e.distX > e.distY && e.distX < -e.distY) ||
            (e.distX < e.distY && e.distX > -e.distY)) {
            e.preventDefault();
            return;
        }

        // To allow the slide to keep step with the finger,
        // temporarily disable transitions.
        wrap.addClass('notransition');

    }).on('move', function(e) {

        var left = 100 * e.distX / wrap.width();

        // Move slides with the finger
        if (e.distX < 0) {
            if (slides[i + 1]) {
                slides[i].style.left = left + '%';
                slides[i + 1].style.left = (left + 100) + '%';
            } else {
                slides[i].style.left = left/4 + '%';
            }
        }
        if (e.distX > 0) {
            if (slides[i - 1]) {
                slides[i].style.left = left + '%';
                slides[i - 1].style.left = (left-100)+'%';
            } else {
                slides[i].style.left = left/5 + '%';
            }
        }
    }).on('moveend', function(e) {
        wrap.removeClass('notransition');

        slides[i].style.left = '';

        if (slides[i+1])
            slides[i+1].style.left = '';
        if (slides[i-1])
            slides[i-1].style.left = '';
    });

    $(document).on('click', '.nuggets li', function(e) {
        var target = $('.nuggets li').index(e.currentTarget);
        slides.eq(target).trigger('activate');
        e.preventDefault();
    });

    setInterval(function(){
        slides.eq(i).trigger('swipeleft');
    }, 10000);
































    $('#login .modal-header a.ui-btn').click(function(){
        window.location='/';
    });

    var headerHeight = $('#header').outerHeight(true),
        focusOffset = headerHeight + $(window).height() / 4;

    $('.modal-backdrop').click(function(){return False;});

    $(window).scroll(function() {
        var subv = Math.max(0, Math.min(10, $(document).scrollTop()))*0.7;
        $('#header').css({'padding-top': 10 - subv, 'padding-bottom': 10 - subv});
    });

    $('#signup-header-link').bind('click' , function() {
        // google analytics, fire tracking event
        _gaq.push(['_trackEvent', 'Singup', 'Menu']);
    });

    $('#login-header-link').click(function(e) {
        // google analytics, fire tracking event
        _gaq.push(['_trackEvent', 'Login', 'Menu']);
    });

    $('#bottom-signup-button').bind('click' , function() {
        // google analytics, fire tracking event
        _gaq.push(['_trackEvent', 'Singup', 'Bottom']);
    });

    $('#top-signup-button').bind('click' , function() {
        // google analytics, fire tracking event
        _gaq.push(['_trackEvent', 'Singup', 'Top']);
    });

    $('#privacy-policy-link').click(function() {
        $('#privacy-policy').modal();
        // google analytics, fire tracking event
        _gaq.push(['_trackEvent', 'Privacy Policy', 'Footer']);
        return false;
    });


    $(document).on('keyup change click', '#pwreset .modal-body input', function() {
        var pass1 = $("#pwreset input[name='password']").val();
        var pass2 = $("#pwreset input[name='password_confirm']").val();
        if (pass1.length && pass1==pass2) {
            //$('#pwreset .modal-footer input').button('enable');
        } else {
            //$('#pwreset .modal-footer input').button('disable');
        }
    });

    $(document).on('keyup change click', '#pwset .modal-body input', function() {
        var pass1 = $("#pwset input[name='password']").val();
        var pass2 = $("#pwset input[name='password_confirm']").val();
        if (pass1.length && pass1==pass2) {
            //$('#pwset .modal-footer input').button('enable');
        } else {
            //$('#pwset .modal-footer input').button('disable');
        }
    });

    $('#promo-container-link').click(function(e) {
        e.preventDefault();
        e.stopPropagation();
        $('#promo-code-container').show();
        $('#promo-question').hide();
    });

    // Reset password client-side mail validation
    $('#pwreset .modal-footer input').click(function(e) {
        var $this = $(this),
            inputfield = $('#pwreset .modal-body input'),
            loader = $('#pwreset .modal-footer .ajax-loader'),
            ajaxerror = $('#pwreset .modal-footer .ajax-error');
        e.preventDefault();
        e.stopPropagation();
        if (!$this.hasClass('disabled')) {
            var pass1 = $("#pwreset input[name='password']").val();
            var pass2 = $("#pwreset input[name='password_confirm']").val();
            if (pass1.length && pass1 != pass2) {
                $('#pwreset .modal-footer input').button('disable');
            }
            else if (pass1.length < 6) {
                ajaxerror.text('Password too short').show();
            } else if (((!(pass1.match(/([0-9])/))) && (!(pass1.match(/([!,%,&,@,#,$,^,*,?,_,~])/)))) || (!(pass1.match(/([a-zA-Z])/)))) {
                ajaxerror.text('Password strengh too low').show();
            } else {
                $this.addClass('disabled');
                inputfield.attr('disabled', true);
                loader.fadeIn(200);
                var mail = inputfield.val();
                var pwreset_key = document.location.search.split('?key=')[1];
                $.ajax({
                    type: "POST",
                    data: 'password=' + encodeURIComponent(pass1) + '&key=' + pwreset_key,
                    url: '/reset_password',
                    headers: { "cache-control": "no-cache" },
                    success: function(data) {
                        loader.fadeOut(200);
                        $this.removeClass('disabled');
                        inputfield.attr('disabled', false);
                        ajaxerror.text('Success!').show();
                        setTimeout('window.location = "/#login";', 300);
                        // google analytics, fire tracking event
                        _gaq.push(['_trackEvent', 'Reset password', 'Success']);
                    },
                    error: function(jqXHR, textStatus, errorThrown) {
                        loader.hide();
                        $this.removeClass('disabled');
                        inputfield.attr('disabled', false);
                        if (jqXHR.status == 400){
                            ajaxerror.text('Bad request!').show();
                            // google analytics, fire tracking event
                            _gaq.push(['_trackEvent', 'Forgot', 'Bad request']);
                        } else if (jqXHR.status == 405) {
                            ajaxerror.text('User not activated').show();
                            // google analytics, fire tracking event
                           _gaq.push(['_trackEvent', 'Reset password', 'Not activated']);
                        } else {
                            ajaxerror.text('Error while sending request.').show();
                            // google analytics, fire tracking event
                            _gaq.push(['_trackEvent', 'Reset password', 'Error']);
                        }
                        setTimeout(function() {
                            ajaxerror.fadeOut(200, function() {
                                ajaxerror.text('');
                            });
                        }, 2000);
                    }
                });
            }
        }
    });


    // Forgot password client-side mail validation
    $(document).on('keyup change click', '#forgot .modal-body input', function() {
        var mail = $(this).val();
        if (validateEmail(mail)) {
            $('#forgot .modal-footer input').button('enable');
        } else {
            $('#forgot .modal-footer input').button('disable');
        }
    });


    //
    // Login modal behavior.
    //

    // Plug in to detect browser autofill
    (function($) {
        $.fn.listenForChange = function(options) {
            settings = $.extend({
                interval: 700
            }, options);

            var jquery_object = this;
            var current_focus = null;

            jquery_object.focus( function() {
                current_focus = this;
            }).blur( function() {
                current_focus = null;
            });

            setInterval(function() {
                jquery_object.each(function() {
                    if ($(this).data('change_listener') == undefined) {
                        $(this).data('change_listener', $(this).val());
                        return;
                    }
                    if ($(this).data('change_listener') == $(this).val()) {
                        return;
                    }
                    if (this == current_focus) {
                        return;
                    }
                    $(this).trigger('change');
                    $(this).data('change_listener', $(this).val());
                });
            }, settings.interval);
            return this;
        };
    })(jQuery);

    $('#login .modal-body #email').listenForChange();
    $('#login .modal-body #password').listenForChange();

    $(document).on('keyup change blur', '#login .modal-body input', function() {
        var mail = $('#login .modal-body #email').val(),
            pass = $('#login .modal-body #password').val();
        if (validateEmail(mail) && pass && pass.length > 0) {
            $('#login .modal-footer input').button('enable');
        } else {
            $('#login .modal-footer input').button('disable');
        }
    });

});

function toggleLEDs() {
    $('#upper-right-back').toggleClass('turnon');
    setTimeout(toggleLEDs, Math.random() * 100 + 33);
}

// Close modals on escape
function closeOnEscape(e) {
    if (e.keyCode == 27) {
        var target = $(e.currentTarget).closest('.modal');
        target.dialog('close');
    }
    if (e.keyCode == 13) {
        $('#pwreset .modal-footer input:enabled').click();
        $('#pwset .modal-footer input:enabled').click();
        $('#forgot .modal-footer input:enabled').click();
    }
}

$(document).on('keyup keydown keypress', '.modal', closeOnEscape);
$(document).on('keyup keydown keypress', '.modal input', closeOnEscape);

$(document).on('pageshow', '#signup', function() {
    $('#signup-button').button('disable');
    $('#signup input#email').val('');
    $('#signup input#promo_code').val('');
    $('#signup input#name').focus();
    //add it in the DOM queue to ensure it runs after drawing the element
    setTimeout(function(){
        $('#signup input#name').focus();
    },0);

});

$(document).on('pageshow', '#pwreset', function() {
    $('#pwreset .modal-footer input').button('disable');
    $('#pwreset input#password').val('');
    $('#pwreset input#password_confirm').val('');

    //add it in the DOM queue to ensure it runs after drawing the element
    setTimeout(function(){
        $('#pwreset input#password').focus();
    },0);

});

$(document).on('pageshow', '#pwset', function() {
    $('#pwset .modal-footer input').button('disable');
    $('#pwset input#password').val('');
    $('#pwset input#password_confirm').val('');

    //add it in the DOM queue to ensure it runs after drawing the element
    setTimeout(function(){
        $('#pwset input#password').focus();
    },0);

});

$(document).on('pageshow', '#login', function() {
    $('#login .modal-footer input').button('disable');
    $('#login input#email').val('');
    $('#login input#password').val('');
    $('#login input#email').focus();
    //add it in the DOM queue to ensure it runs after drawing the element
    setTimeout(function(){
        $('#login input#email').focus();
    },0);
});

$(document).on('pageshow', '#forgot', function() {
    $('#forgot .modal-footer input').button('disable');
    $('#forgot input#email').val('');
    $('#forgot input#email').focus();
    //add it in the DOM queue to ensure it runs after drawing the element
    setTimeout(function(){
        $('#forgot input#email').focus();
    },0);
});

// email validation
// http://www.zparacha.com/validate-email-address-using-javascript-regular-expression/
function validateEmail(elementValue){
   var emailPattern = /^[a-zA-Z0-9._-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,4}$/;
   return emailPattern.test(elementValue);
}


// jquery.event.move
//
// 1.3.6
//
// Stephen Band
//
// Triggers 'movestart', 'move' and 'moveend' events after
// mousemoves following a mousedown cross a distance threshold,
// similar to the native 'dragstart', 'drag' and 'dragend' events.
// Move events are throttled to animation frames. Move event objects
// have the properties:
//
// pageX:
// pageY:   Page coordinates of pointer.
// startX:
// startY:  Page coordinates of pointer at movestart.
// distX:
// distY:  Distance the pointer has moved since movestart.
// deltaX:
// deltaY:  Distance the finger has moved since last event.
// velocityX:
// velocityY:  Average velocity over last few events.


(function (module) {
        if (typeof define === 'function' && define.amd) {
                // AMD. Register as an anonymous module.
                define(['jquery'], module);
        } else {
                // Browser globals
                module(jQuery);
        }
})(function(jQuery, undefined){

        var // Number of pixels a pressed pointer travels before movestart
            // event is fired.
            threshold = 6,

            add = jQuery.event.add,

            remove = jQuery.event.remove,

            // Just sugar, so we can have arguments in the same order as
            // add and remove.
            trigger = function(node, type, data) {
                    jQuery.event.trigger(type, data, node);
            },

            // Shim for requestAnimationFrame, falling back to timer. See:
            // see http://paulirish.com/2011/requestanimationframe-for-smart-animating/
            requestFrame = (function(){
                    return (
                            window.requestAnimationFrame ||
                            window.webkitRequestAnimationFrame ||
                            window.mozRequestAnimationFrame ||
                            window.oRequestAnimationFrame ||
                            window.msRequestAnimationFrame ||
                            function(fn, element){
                                    return window.setTimeout(function(){
                                            fn();
                                    }, 25);
                            }
                    );
            })(),

            ignoreTags = {
                    textarea: true,
                    input: true,
                    select: true,
                    button: true
            },

            mouseevents = {
                    move: 'mousemove',
                    cancel: 'mouseup dragstart',
                    end: 'mouseup'
            },

            touchevents = {
                    move: 'touchmove',
                    cancel: 'touchend',
                    end: 'touchend'
            };


        // Constructors

        function Timer(fn){
                var callback = fn,
                    active = false,
                    running = false;

                function trigger(time) {
                        if (active){
                                callback();
                                requestFrame(trigger);
                                running = true;
                                active = false;
                        }
                        else {
                                running = false;
                        }
                }

                this.kick = function(fn) {
                        active = true;
                        if (!running) { trigger(); }
                };

                this.end = function(fn) {
                        var cb = callback;

                        if (!fn) { return; }

                        // If the timer is not running, simply call the end callback.
                        if (!running) {
                                fn();
                        }
                        // If the timer is running, and has been kicked lately, then
                        // queue up the current callback and the end callback, otherwise
                        // just the end callback.
                        else {
                                callback = active ?
                                        function(){ cb(); fn(); } :
                                        fn ;

                                active = true;
                        }
                };
        }


        // Functions

        function returnTrue() {
                return true;
        }

        function returnFalse() {
                return false;
        }

        function preventDefault(e) {
                e.preventDefault();
        }

        function preventIgnoreTags(e) {
                // Don't prevent interaction with form elements.
                if (ignoreTags[ e.target.tagName.toLowerCase() ]) { return; }

                e.preventDefault();
        }

        function isLeftButton(e) {
                // Ignore mousedowns on any button other than the left (or primary)
                // mouse button, or when a modifier key is pressed.
                return (e.which === 1 && !e.ctrlKey && !e.altKey);
        }

        function identifiedTouch(touchList, id) {
                var i, l;

                if (touchList.identifiedTouch) {
                        return touchList.identifiedTouch(id);
                }

                // touchList.identifiedTouch() does not exist in
                // webkit yet… we must do the search ourselves...

                i = -1;
                l = touchList.length;

                while (++i < l) {
                        if (touchList[i].identifier === id) {
                                return touchList[i];
                        }
                }
        }

        function changedTouch(e, event) {
                var touch = identifiedTouch(e.changedTouches, event.identifier);

                // This isn't the touch you're looking for.
                if (!touch) { return; }

                // Chrome Android (at least) includes touches that have not
                // changed in e.changedTouches. That's a bit annoying. Check
                // that this touch has changed.
                if (touch.pageX === event.pageX && touch.pageY === event.pageY) { return; }

                return touch;
        }


        // Handlers that decide when the first movestart is triggered

        function mousedown(e){
                var data;

                if (!isLeftButton(e)) { return; }

                data = {
                        target: e.target,
                        startX: e.pageX,
                        startY: e.pageY,
                        timeStamp: e.timeStamp
                };

                add(document, mouseevents.move, mousemove, data);
                add(document, mouseevents.cancel, mouseend, data);
        }

        function mousemove(e){
                var data = e.data;

                checkThreshold(e, data, e, removeMouse);
        }

        function mouseend(e) {
                removeMouse();
        }

        function removeMouse() {
                remove(document, mouseevents.move, mousemove);
                remove(document, mouseevents.cancel, mouseend);
        }

        function touchstart(e) {
                var touch, template;

                // Don't get in the way of interaction with form elements.
                if (ignoreTags[ e.target.tagName.toLowerCase() ]) { return; }

                touch = e.changedTouches[0];

                // iOS live updates the touch objects whereas Android gives us copies.
                // That means we can't trust the touchstart object to stay the same,
                // so we must copy the data. This object acts as a template for
                // movestart, move and moveend event objects.
                template = {
                        target: touch.target,
                        startX: touch.pageX,
                        startY: touch.pageY,
                        timeStamp: e.timeStamp,
                        identifier: touch.identifier
                };

                // Use the touch identifier as a namespace, so that we can later
                // remove handlers pertaining only to this touch.
                add(document, touchevents.move + '.' + touch.identifier, touchmove, template);
                add(document, touchevents.cancel + '.' + touch.identifier, touchend, template);
        }

        function touchmove(e){
                var data = e.data,
                    touch = changedTouch(e, data);

                if (!touch) { return; }

                checkThreshold(e, data, touch, removeTouch);
        }

        function touchend(e) {
                var template = e.data,
                    touch = identifiedTouch(e.changedTouches, template.identifier);

                if (!touch) { return; }

                removeTouch(template.identifier);
        }

        function removeTouch(identifier) {
                remove(document, '.' + identifier, touchmove);
                remove(document, '.' + identifier, touchend);
        }


        // Logic for deciding when to trigger a movestart.

        function checkThreshold(e, template, touch, fn) {
                var distX = touch.pageX - template.startX,
                    distY = touch.pageY - template.startY;

                // Do nothing if the threshold has not been crossed.
                if ((distX * distX) + (distY * distY) < (threshold * threshold)) { return; }

                triggerStart(e, template, touch, distX, distY, fn);
        }

        function handled() {
                // this._handled should return false once, and after return true.
                this._handled = returnTrue;
                return false;
        }

        function flagAsHandled(e) {
                e._handled();
        }

        function triggerStart(e, template, touch, distX, distY, fn) {
                var node = template.target,
                    touches, time;

                touches = e.targetTouches;
                time = e.timeStamp - template.timeStamp;

                // Create a movestart object with some special properties that
                // are passed only to the movestart handlers.
                template.type = 'movestart';
                template.distX = distX;
                template.distY = distY;
                template.deltaX = distX;
                template.deltaY = distY;
                template.pageX = touch.pageX;
                template.pageY = touch.pageY;
                template.velocityX = distX / time;
                template.velocityY = distY / time;
                template.targetTouches = touches;
                template.finger = touches ?
                        touches.length :
                        1 ;

                // The _handled method is fired to tell the default movestart
                // handler that one of the move events is bound.
                template._handled = handled;

                // Pass the touchmove event so it can be prevented if or when
                // movestart is handled.
                template._preventTouchmoveDefault = function() {
                        e.preventDefault();
                };

                // Trigger the movestart event.
                trigger(template.target, template);

                // Unbind handlers that tracked the touch or mouse up till now.
                fn(template.identifier);
        }


        // Handlers that control what happens following a movestart

        function activeMousemove(e) {
                var timer = e.data.timer;

                e.data.touch = e;
                e.data.timeStamp = e.timeStamp;
                timer.kick();
        }

        function activeMouseend(e) {
                var event = e.data.event,
                    timer = e.data.timer;

                removeActiveMouse();

                endEvent(event, timer, function() {
                        // Unbind the click suppressor, waiting until after mouseup
                        // has been handled.
                        setTimeout(function(){
                                remove(event.target, 'click', returnFalse);
                        }, 0);
                });
        }

        function removeActiveMouse(event) {
                remove(document, mouseevents.move, activeMousemove);
                remove(document, mouseevents.end, activeMouseend);
        }

        function activeTouchmove(e) {
                var event = e.data.event,
                    timer = e.data.timer,
                    touch = changedTouch(e, event);

                if (!touch) { return; }

                // Stop the interface from gesturing
                e.preventDefault();

                event.targetTouches = e.targetTouches;
                e.data.touch = touch;
                e.data.timeStamp = e.timeStamp;
                timer.kick();
        }

        function activeTouchend(e) {
                var event = e.data.event,
                    timer = e.data.timer,
                    touch = identifiedTouch(e.changedTouches, event.identifier);

                // This isn't the touch you're looking for.
                if (!touch) { return; }

                removeActiveTouch(event);
                endEvent(event, timer);
        }

        function removeActiveTouch(event) {
                remove(document, '.' + event.identifier, activeTouchmove);
                remove(document, '.' + event.identifier, activeTouchend);
        }


        // Logic for triggering move and moveend events

        function updateEvent(event, touch, timeStamp, timer) {
                var time = timeStamp - event.timeStamp;

                event.type = 'move';
                event.distX =  touch.pageX - event.startX;
                event.distY =  touch.pageY - event.startY;
                event.deltaX = touch.pageX - event.pageX;
                event.deltaY = touch.pageY - event.pageY;

                // Average the velocity of the last few events using a decay
                // curve to even out spurious jumps in values.
                event.velocityX = 0.3 * event.velocityX + 0.7 * event.deltaX / time;
                event.velocityY = 0.3 * event.velocityY + 0.7 * event.deltaY / time;
                event.pageX =  touch.pageX;
                event.pageY =  touch.pageY;
        }

        function endEvent(event, timer, fn) {
                timer.end(function(){
                        event.type = 'moveend';

                        trigger(event.target, event);

                        return fn && fn();
                });
        }


        // jQuery special event definition

        function setup(data, namespaces, eventHandle) {
                // Stop the node from being dragged
                //add(this, 'dragstart.move drag.move', preventDefault);

                // Prevent text selection and touch interface scrolling
                //add(this, 'mousedown.move', preventIgnoreTags);

                // Tell movestart default handler that we've handled this
                add(this, 'movestart.move', flagAsHandled);

                // Don't bind to the DOM. For speed.
                return true;
        }

        function teardown(namespaces) {
                remove(this, 'dragstart drag', preventDefault);
                remove(this, 'mousedown touchstart', preventIgnoreTags);
                remove(this, 'movestart', flagAsHandled);

                // Don't bind to the DOM. For speed.
                return true;
        }

        function addMethod(handleObj) {
                // We're not interested in preventing defaults for handlers that
                // come from internal move or moveend bindings
                if (handleObj.namespace === "move" || handleObj.namespace === "moveend") {
                        return;
                }

                // Stop the node from being dragged
                add(this, 'dragstart.' + handleObj.guid + ' drag.' + handleObj.guid, preventDefault, undefined, handleObj.selector);

                // Prevent text selection and touch interface scrolling
                add(this, 'mousedown.' + handleObj.guid, preventIgnoreTags, undefined, handleObj.selector);
        }

        function removeMethod(handleObj) {
                if (handleObj.namespace === "move" || handleObj.namespace === "moveend") {
                        return;
                }

                remove(this, 'dragstart.' + handleObj.guid + ' drag.' + handleObj.guid);
                remove(this, 'mousedown.' + handleObj.guid);
        }

        jQuery.event.special.movestart = {
                setup: setup,
                teardown: teardown,
                add: addMethod,
                remove: removeMethod,

                _default: function(e) {
                        var event, data;

                        // If no move events were bound to any ancestors of this
                        // target, high tail it out of here.
                        if (!e._handled()) { return; }

                        function update(time) {
                                updateEvent(event, data.touch, data.timeStamp);
                                trigger(e.target, event);
                        }

                        event = {
                                target: e.target,
                                startX: e.startX,
                                startY: e.startY,
                                pageX: e.pageX,
                                pageY: e.pageY,
                                distX: e.distX,
                                distY: e.distY,
                                deltaX: e.deltaX,
                                deltaY: e.deltaY,
                                velocityX: e.velocityX,
                                velocityY: e.velocityY,
                                timeStamp: e.timeStamp,
                                identifier: e.identifier,
                                targetTouches: e.targetTouches,
                                finger: e.finger
                        };

                        data = {
                                event: event,
                                timer: new Timer(update),
                                touch: undefined,
                                timeStamp: undefined
                        };

                        if (e.identifier === undefined) {
                                // We're dealing with a mouse
                                // Stop clicks from propagating during a move
                                add(e.target, 'click', returnFalse);
                                add(document, mouseevents.move, activeMousemove, data);
                                add(document, mouseevents.end, activeMouseend, data);
                        }
                        else {
                                // We're dealing with a touch. Stop touchmove doing
                                // anything defaulty.
                                e._preventTouchmoveDefault();
                                add(document, touchevents.move + '.' + e.identifier, activeTouchmove, data);
                                add(document, touchevents.end + '.' + e.identifier, activeTouchend, data);
                        }
                }
        };

        jQuery.event.special.move = {
                setup: function() {
                        // Bind a noop to movestart. Why? It's the movestart
                        // setup that decides whether other move events are fired.
                        add(this, 'movestart.move', jQuery.noop);
                },

                teardown: function() {
                        remove(this, 'movestart.move', jQuery.noop);
                }
        };

        jQuery.event.special.moveend = {
                setup: function() {
                        // Bind a noop to movestart. Why? It's the movestart
                        // setup that decides whether other move events are fired.
                        add(this, 'movestart.moveend', jQuery.noop);
                },

                teardown: function() {
                        remove(this, 'movestart.moveend', jQuery.noop);
                }
        };

        add(document, 'mousedown.move', mousedown);
        add(document, 'touchstart.move', touchstart);

        // Make jQuery copy touch event properties over to the jQuery event
        // object, if they are not already listed. But only do the ones we
        // really need. IE7/8 do not have Array#indexOf(), but nor do they
        // have touch events, so let's assume we can ignore them.
        if (typeof Array.prototype.indexOf === 'function') {
                (function(jQuery, undefined){
                        var props = ["changedTouches", "targetTouches"],
                            l = props.length;

                        while (l--) {
                                if (jQuery.event.props.indexOf(props[l]) === -1) {
                                        jQuery.event.props.push(props[l]);
                                }
                        }
                })(jQuery);
        };
});

// jQuery.event.swipe
// 0.5
// Stephen Band

// Dependencies
// jQuery.event.move 1.2

// One of swipeleft, swiperight, swipeup or swipedown is triggered on
// moveend, when the move has covered a threshold ratio of the dimension
// of the target node, or has gone really fast. Threshold and velocity
// sensitivity changed with:
//
// jQuery.event.special.swipe.settings.threshold
// jQuery.event.special.swipe.settings.sensitivity

(function (module) {
        if (typeof define === 'function' && define.amd) {
                // AMD. Register as an anonymous module.
                define(['jquery'], module);
        } else {
                // Browser globals
                module(jQuery);
        }
})(function(jQuery, undefined){
        var add = jQuery.event.add,

            remove = jQuery.event.remove,

            // Just sugar, so we can have arguments in the same order as
            // add and remove.
            trigger = function(node, type, data) {
                    jQuery.event.trigger(type, data, node);
            },

            settings = {
                    // Ratio of distance over target finger must travel to be
                    // considered a swipe.
                    threshold: 0.4,
                    // Faster fingers can travel shorter distances to be considered
                    // swipes. 'sensitivity' controls how much. Bigger is shorter.
                    sensitivity: 6
            };

        function moveend(e) {
                var w, h, event;

                w = e.target.offsetWidth;
                h = e.target.offsetHeight;

                // Copy over some useful properties from the move event
                event = {
                        distX: e.distX,
                        distY: e.distY,
                        velocityX: e.velocityX,
                        velocityY: e.velocityY,
                        finger: e.finger
                };

                // Find out which of the four directions was swiped
                if (e.distX > e.distY) {
                        if (e.distX > -e.distY) {
                                if (e.distX/w > settings.threshold || e.velocityX * e.distX/w * settings.sensitivity > 1) {
                                        event.type = 'swiperight';
                                        trigger(e.currentTarget, event);
                                }
                        }
                        else {
                                if (-e.distY/h > settings.threshold || e.velocityY * e.distY/w * settings.sensitivity > 1) {
                                        event.type = 'swipeup';
                                        trigger(e.currentTarget, event);
                                }
                        }
                }
                else {
                        if (e.distX > -e.distY) {
                                if (e.distY/h > settings.threshold || e.velocityY * e.distY/w * settings.sensitivity > 1) {
                                        event.type = 'swipedown';
                                        trigger(e.currentTarget, event);
                                }
                        }
                        else {
                                if (-e.distX/w > settings.threshold || e.velocityX * e.distX/w * settings.sensitivity > 1) {
                                        event.type = 'swipeleft';
                                        trigger(e.currentTarget, event);
                                }
                        }
                }
        }

        function getData(node) {
                var data = jQuery.data(node, 'event_swipe');

                if (!data) {
                        data = { count: 0 };
                        jQuery.data(node, 'event_swipe', data);
                }

                return data;
        }

        jQuery.event.special.swipe =
        jQuery.event.special.swipeleft =
        jQuery.event.special.swiperight =
        jQuery.event.special.swipeup =
        jQuery.event.special.swipedown = {
                setup: function( data, namespaces, eventHandle ) {
                        var data = getData(this);

                        // If another swipe event is already setup, don't setup again.
                        if (data.count++ > 0) { return; }

                        add(this, 'moveend', moveend);

                        return true;
                },

                teardown: function() {
                        var data = getData(this);

                        // If another swipe event is still setup, don't teardown.
                        if (--data.count > 0) { return; }

                        remove(this, 'moveend', moveend);

                        return true;
                },

                settings: settings
        };
});
