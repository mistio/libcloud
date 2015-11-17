$(function () {
    Mist.init();
});

var Mist = {
    // attributes
    name         : null,
    email        : null,
    promoUrlToken: null,
    service      : null,
    returnTo     : null,
    key          : null,
    pw_reset     : null,
    pw_set       : null,
    login        : null,
    signup       : null,

    // methods
    init         : function () {
        this.setDefault();
        this.handleDefault();
        this.setPromos();
        this.handleSocial();
        this.handlePricing();
        this.modalFormsToggle();
        this.register();
        this.signin();
        this.passwordSet();
        this.passwordReset();
        this.passwordRequestReset();
        this.activeMenuLinks();
        this.testimonials();
        this.teamGrid();
        this.animations();
        this.sideNav();
        this.scrollTo();
        this.controlGif();
    },
    // Pass data from backend
    setUserData  : function (name, email) {
        Mist.name  = name || 'friend';
        Mist.email = email;
        $('.name').text(name);
        $('.email').text(email);
    },
    setDefault   : function () {
        // Default variables passed by the backend
        Mist.promoUrlToken = (window.PROMO_TOKEN === undefined) ? null : window.PROMO_TOKEN;
        Mist.service       = (window.SERVICE === undefined) ? null : window.SERVICE;
        Mist.returnTo      = window.RETURN_TO || window.location.hash;
        Mist.key           = window.location.search.split('?key=')[1];
        Mist.pw_reset      = (window.PW_RESET === undefined) ? null : window.PW_RESET;
        Mist.pw_set        = (window.PW_SET === undefined) ? null : window.PW_SET;
        Mist.login         = (window.LOGIN === undefined) ? null : window.LOGIN;
        Mist.signup        = (window.SIGNUP === undefined) ? null : window.SIGNUP;
    },
    handleDefault: function () {
        // Handle variables passed by backend accordingly
        if (Mist.pw_reset) {
            setTimeout(function () {
                $('#modalPasswordReset').openModal();
            }, 500);
        }

        if (Mist.pw_set) {
            setTimeout(function () {
                $('#modalPasswordSet').openModal();
            }, 500);
        }

        // This toggles login modal for platform's forced logout
        if (Mist.login || Mist.returnTo) {
            setTimeout(function () {
                $('#modalLogin').openModal();
            }, 500);
        }

        if (Mist.signup) {
            setTimeout(function () {
                $('#modalRegister').openModal();
            }, 500);
        }
    },
    setPromos    : function () {
        if (window.location.href.indexOf('pricing') < 0 && Mist.promoUrlToken) {
            $.ajax({
                type   : 'GET',
                url    : '/promo_codes/' + Mist.promoUrlToken,
                headers: {'cache-control': 'no-cache'},
                success: function (data) {
                    // Store promo to pass it around the page
                    sessionStorage.setItem('promo', JSON.stringify(data));
                    updateSignUpButtons(data);
                }
            });
        }

        // Check if promo code exists in session
        // (occurs when user visits splash page from pricing page)
        var promo = JSON.parse(sessionStorage.getItem('promo'));
        if (promo) {
            Mist.promoUrlToken = promo.urlToken;
            updateSignUpButtons(promo);
        }

        function updateSignUpButtons(promo) {
            var newText = 'Get Started with ' + promo.discount + '% Off';
            $('#top-signup-button').text(newText);
        }
    },
    handleSocial: function() {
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
        ', social_shown = false;

        if (!social_shown) {
            setTimeout(function () {
                $('.footer-social').html(social);
                $('#tumblr-content').html('<script type="text/javascript" src="/core/tumblrBadge-1.1.js"></script>');

                $('.footer-tweet').html('<a class="twitter-timeline" data-chrome="nofooter" width="300" height="300" data-dnt="true" href="https://twitter.com/mist_io"  data-widget-id="318318483739918336">Tweets by @mist_io</a><script>!function(d,s,id){var js,fjs=d.getElementsByTagName(s)[0];if(!d.getElementById(id)){js=d.createElement(s);js.id=id;js.src="//platform.twitter.com/widgets.js";fjs.parentNode.insertBefore(js,fjs);}}(document,"script","twitter-wjs");</script><div id="tweet-icon"></div>');
                social_shown = true;
            }, 4000);
        }
    },
    handlePricing: function() {
        $('.plan-get').on('click', function() {
            var plan = $(this).data('plan');

            sessionStorage.setItem('selectedPlan', plan);  // Store it to session
            ga('send','event', 'Signup', plan);
            $('#modalRegister').openModal();         // Click the top signup button
        })
    },

    // Forms Handlers
    modalFormsToggle    : function () {
        $('.email-btn').on('click', function (e) {
            e.preventDefault();

            $(this)
                .hide(0)
                .closest('.modal-content').find('.social-buttons').hide(0).end()
                .closest('.modal-content').find('form').show(0).end()
                .closest('.modal-content').find('.social-statement').show(0);
        });

        $('.modal-trigger').leanModal({
            complete: function () {
                $('.modal-content')
                    .find('#loginForm, #registerForm, .social-statement, form .progress').hide(0).end()
                    .find('.email-btn, .social-buttons').show(0).end()
                    .find('input').val('').removeClass('valid').end()
                    .find('.input-field').removeClass('has-error has-success').end()
                    .find('label').removeClass('active').end()
                    .find('.help-block').remove();
            }
        });

        $('.trigger-terms').leanModal({
            opacity: 0
        });
    },
    register            : function () {

        /* Signup with Google */
        $('.signup-gl').click(function () {
            var url = "./social_auth/login/google-oauth2";
            $(location).attr('href', url);
        });

        /* Signup with GitHub */
        $('.signup-gt').click(function () {
            var url = "./social_auth/login/github";
            $(location).attr('href', url);
        });

        $.validator.addMethod("customRequired", function (value, element, params) {
            return value.trim().length > 0;
        }, $.validator.format('<i class="mdi-navigation-close"></i>&nbsp;Please enter your name'));

        $('#registerForm').validate({
            errorElement  : "p",
            errorClass    : "help-block invalid",
            rules         : {
                name : {
                    customRequired: true
                },
                email: {
                    required: true,
                    email   : true
                }
            },
            messages      : {
                email: {
                    required: '<i class="mdi-navigation-close"></i>&nbsp;Please enter your email',
                    email   : '<i class="mdi-navigation-close"></i>&nbsp;Please enter a valid email address'
                }
            },
            onkeyup       : function (element, event) {
                $(element).valid();
            },
            highlight     : function (element, errorClass, validClass) {
                $(element).removeClass('valid');
                $(element)
                    .closest('div').removeClass('has-success').addClass('has-error');
            },
            errorPlacement: function (error, element) {
                element.after(error);
            },
            success       : function (label, element) {
                label.addClass('valid');
                $(element).closest('div')
                    .removeClass('has-error').addClass('has-success');
            },
            invalidHandler: function (event, validator) {
                var errors = validator.numberOfInvalids();
                if (errors > 0) {
                    Materialize.toast('Please enter valid data!', 4000);
                }
            },
            submitHandler : function (form) {
                var myform        = $(form),
                    name          = myform.find('input[name="name"]').val().trim(),
                    email         = myform.find('input[name="email"]').val().trim(),
                    inputs        = myform.find('input, button'),
                    token         = Mist.promoUrlToken,
                    selected_plan = sessionStorage.getItem('selectedPlan');

                myform.find('.help-block').remove();

                $.ajax({
                    url       : '/register',
                    type      : 'POST',
                    cache     : false,
                    data      : JSON.stringify({
                        name         : name,
                        email        : email,
                        token        : token,
                        selected_plan: selected_plan
                    }),
                    success   : function () {
                        // Close signup popup
                        $('#modalRegister').closeModal();

                        // Set Mist user data
                        Mist.setUserData(name, email);

                        // Redirect user
                        setTimeout(function () {
                            $('#modalSuccess').openModal();
                        }, 500);

                        // google analytics, fire tracking event
                        ga('send', 'event', 'Register', 'Success');

                        //mixpanel tracking event
                        mixpanel.track('Clicked Register button');
                        if (name.split(" ").length == 1) {
                            last_name = "";
                        }
                        else {
                            last_name = name.split(" ")[1];
                        }
                        mixpanel.people.set({
                            '$email'           : email,
                            '$first_name'      : name.split(" ")[0],
                            '$last_name'       : last_name,
                            'Status'           : 'Pending',
                            'Registration date': new Date()
                        });
                        mixpanel.alias(email);
                    },
                    error     : function (jqXHR) {
                        // Show errors
                        if (jqXHR.status == 409) {
                            Materialize.toast('Already registered!', 4000);
                            // google analytics, fire tracking event
                            ga('send', 'event', 'Register', 'Already Registered');
                        }
                        else if (jqXHR.status == 400) {
                            Materialize.toast(jqXHR.responseText, 4000);
                            // google analytics, fire tracking event
                            ga('send', 'event', 'Register', 'Invalid email');
                        }
                        else if (jqXHR.status == 405) {
                            Materialize.toast('Email provider is banned!', 4000);
                            // google analytics, fire tracking event
                            ga('send', 'event', 'Register', 'Invalid email');
                        }
                        else {
                            Materialize.toast('Error while sending request!', 4000);
                            // google analytics, fire tracking event
                            ga('send', 'event', 'Register', 'Error');
                        }
                    },
                    beforeSend: function () {
                        myform.closest('.modal').find('.progress').show();
                        inputs.prop("disabled", true);
                    },
                    complete  : function () {
                        myform.closest('.modal').find('.progress').hide();
                        inputs.prop("disabled", false);
                    }
                });
            }
        });
    },
    signin              : function () {

        /* Signup with Google */
        $('.signin-gl').click(function () {
            var url = "./social_auth/login/google-oauth2";
            $(location).attr('href', url);
        });

        /* Signup with GitHub */
        $('.signin-gt').click(function () {
            var url = "./social_auth/login/github";
            $(location).attr('href', url);
        });

        $('#loginForm').validate({
            errorElement  : "p",
            errorClass    : "help-block invalid",
            rules         : {
                email   : {
                    email   : true,
                    required: true
                },
                password: {
                    required: true
                }
            },
            messages      : {
                email   : {
                    email   : '<i class="mdi-navigation-close"></i>&nbsp;Please enter a valid email',
                    required: '<i class="mdi-navigation-close"></i>&nbsp;Please enter your email'
                },
                password: {
                    required: '<i class="mdi-navigation-close"></i>&nbsp;Please enter your password'
                }
            },
            onkeyup       : function (element, event) {
                $(element).valid();
            },
            highlight     : function (element, errorClass, validClass) {
                $(element).removeClass('valid');
                $(element)
                    .closest('div').removeClass('has-success').addClass('has-error');
            },
            errorPlacement: function (error, element) {
                element.after(error);
            },
            success       : function (label, element) {
                label.addClass('valid');
                $(element).closest('div')
                    .removeClass('has-error').addClass('has-success');
            },
            invalidHandler: function (event, validator) {
                var errors = validator.numberOfInvalids();
                if (errors > 0) {
                    Materialize.toast('Please enter valid data!', 4000);
                }
            },
            submitHandler : function (form) {
                var myform   = $(form),
                    email    = myform.find('input[name="email"]').val().trim(),
                    password = myform.find('input[name="password"]').val().trim(),
                    inputs   = myform.find('input, button'),
                    service  = Mist.service,
                    returnTo = Mist.returnTo;

                myform.find('.help-block').remove();

                $.ajax({
                    url       : '/login',
                    type      : 'POST',
                    headers   : {'Csrf-Token': CSRF_TOKEN},
                    cache     : false,
                    data      : JSON.stringify({
                        email    : email,
                        password : password,
                        service  : service,
                        return_to: returnTo
                    }),
                    success   : function (data) {
                        sessionStorage.setItem('promo', null);

                        // Redirect user
                        if (returnTo) {
                            window.location.reload();
                        }
                        else if (data.redirect) {
                            window.location = data.redirect;
                        }
                        else {
                            window.location = '/';
                        }

                        // google analytics, fire tracking event
                        ga('send', 'event', 'Login', 'Success');
                    },
                    error     : function (jqXHR) {
                        if (jqXHR.status == 401) {
                            Materialize.toast('Authentication failed!', 4000);
                        }
                        else {
                            Materialize.toast(jqXHR.responseText, 4000);
                        }

                        // google analytics, fire tracking event
                        ga('send', 'event', 'Login', 'Failure');
                    },
                    beforeSend: function () {
                        myform.closest('.modal').find('.progress').show();
                        inputs.prop("disabled", true);
                    },
                    complete  : function () {
                        myform.closest('.modal').find('.progress').hide();
                        inputs.prop("disabled", false);
                    }
                });
            }
        });
    },
    passwordSet         : function () {
        $.validator.addMethod("regex1", function (value, element, params) {
            var regex = /([0-9])/;

            return regex.test(value);
        }, $.validator.format('<i class="mdi-navigation-close"></i>&nbsp;Your password should have at least one number'));

        $.validator.addMethod("regex2", function (value, element, params) {
            var regex1 = /([a-zA-Z])/, regex2 = /([!,%,&,@,#,$,^,*,?,_,~])/;

            return regex1.test(value) && regex2.test(value);
        }, $.validator.format('<i class="mdi-navigation-close"></i>&nbsp;Your password should contain at least one special character'));

        $('#passwordSetForm').validate({
            errorElement  : "p",
            errorClass    : "help-block invalid",
            rules         : {
                password        : {
                    required : true,
                    regex1   : true,
                    regex2   : true,
                    minlength: 7
                },
                confirm_password: {
                    required: true,
                    equalTo : "#password"
                }
            },
            messages      : {
                password        : {
                    required : '<i class="mdi-navigation-close"></i>&nbsp;Please enter your password',
                    minlength: '<i class="mdi-navigation-close"></i>&nbsp;Password should contain at least 7 characters'
                },
                confirm_password: {
                    required: '<i class="mdi-navigation-close"></i>&nbsp;Please enter your password again',
                    equalTo : '<i class="mdi-navigation-close"></i>&nbsp;Passwords do not match'
                }
            },
            onkeyup       : function (element, event) {
                $(element).valid();
            },
            highlight     : function (element, errorClass, validClass) {
                $(element).removeClass('valid');
                $(element)
                    .closest('div').removeClass('has-success').addClass('has-error');
            },
            errorPlacement: function (error, element) {
                element.after(error);
            },
            success       : function (label, element) {
                label.addClass('valid');
                $(element).closest('div')
                    .removeClass('has-error').addClass('has-success');
            },
            invalidHandler: function (event, validator) {
                var errors = validator.numberOfInvalids();
                if (errors > 0) {
                    Materialize.toast('Please enter valid data!', 4000);
                }
            },
            submitHandler : function (form) {
                var myform   = $(form),
                    password = myform.find('input[name="password"]').val().trim(),
                    key      = Mist.key,
                    inputs   = myform.find('input, button');

                myform.find('.help-block').remove();

                $.ajax({
                    url       : '/set_password',
                    type      : 'POST',
                    cache     : false,
                    data      : JSON.stringify({
                        password: password,
                        key : key
                    }),
                    success   : function (data) {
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
                        ga('send','event', 'Set password', 'Success');
                        mixpanel.track('Succesfully set password');
                    },
                    error     : function (jqXHR) {

                        // Show errors
                        if (jqXHR.status == 400){
                            Materialize.toast('Bad request!', 4000);
                            // google analytics, fire tracking event
                            ga('send','event', 'Set password', 'Bad request');
                        } else if (jqXHR.status == 405) {
                            Materialize.toast('User not activated!', 4000);
                            // google analytics, fire tracking event
                            ga('send','event', 'Set password', 'Not activated');
                        } else {
                            Materialize.toast('Error while sending request!', 4000);
                            // google analytics, fire tracking event
                            ga('send','event', 'Set password', 'Error');
                        }
                    },
                    beforeSend: function () {
                        myform.closest('.modal').find('.progress').show();
                        inputs.prop("disabled", true);
                    },
                    complete  : function () {
                        myform.closest('.modal').find('.progress').hide();
                        inputs.prop("disabled", false);
                    }
                });
            }
        });
    },
    passwordReset       : function () {
        $.validator.addMethod("regex1", function (value, element, params) {
            var regex = /([0-9])/;

            return regex.test(value);
        }, $.validator.format('<i class="mdi-navigation-close"></i>&nbsp;Your password should have at least one number'));

        $.validator.addMethod("regex2", function (value, element, params) {
            var regex1 = /([a-zA-Z])/, regex2 = /([!,%,&,@,#,$,^,*,?,_,~])/;

            return regex1.test(value) && regex2.test(value);
        }, $.validator.format('<i class="mdi-navigation-close"></i>&nbsp;Your password should contain at least one special character'));

        $('#passwordResetForm').validate({
            errorElement  : "p",
            errorClass    : "help-block invalid",
            rules         : {
                password        : {
                    required : true,
                    regex1   : true,
                    regex2   : true,
                    minlength: 7
                },
                confirm_password: {
                    required: true,
                    equalTo : "#reset_password"
                }
            },
            messages      : {
                password        : {
                    required : '<i class="mdi-navigation-close"></i>&nbsp;Please enter your password',
                    minlength: '<i class="mdi-navigation-close"></i>&nbsp;Password should contain at least 7 characters'
                },
                confirm_password: {
                    required: '<i class="mdi-navigation-close"></i>&nbsp;Please enter your password again',
                    equalTo : '<i class="mdi-navigation-close"></i>&nbsp;Passwords do not match'
                }
            },
            onkeyup       : function (element, event) {
                $(element).valid();
            },
            highlight     : function (element, errorClass, validClass) {
                $(element).removeClass('valid');
                $(element)
                    .closest('div').removeClass('has-success').addClass('has-error');
            },
            errorPlacement: function (error, element) {
                element.after(error);
            },
            success       : function (label, element) {
                label.addClass('valid');
                $(element).closest('div')
                    .removeClass('has-error').addClass('has-success');
            },
            invalidHandler: function (event, validator) {
                var errors = validator.numberOfInvalids();
                if (errors > 0) {
                    Materialize.toast('Please enter valid data!', 4000);
                }
            },
            submitHandler : function (form) {
                var myform   = $(form),
                    password = myform.find('input[name="password"]').val().trim(),
                    key      = Mist.key,
                    inputs   = myform.find('input, button');

                myform.find('.help-block').remove();

                $.ajax({
                    url       : '/reset_password',
                    type      : 'POST',
                    cache     : false,
                    data      : JSON.stringify({
                        password: password,
                        key     : key
                    }),
                    success   : function () {
                        // Close popup
                        $('#modalPasswordReset').closeModal();

                        // google analytics, fire tracking event
                        ga('send', 'event', 'Reset password', 'Success');
                        mixpanel.track('Succesfully reset password');

                        window.location.href = '/';
                    },
                    error     : function (jqXHR) {
                        // Show errors
                        if (jqXHR.status == 400) {
                            Materialize.toast('Bad request!', 4000);
                            // google analytics, fire tracking event
                            ga('send', 'event', 'Reset password', 'Bad request');
                        }
                        else if (jqXHR.status == 405) {
                            Materialize.toast('User not activated!', 4000);
                            // google analytics, fire tracking event
                            ga('send', 'event', 'Reset password', 'Not activated');
                        }
                        else {
                            Materialize.toast('Error while sending request!', 4000);
                            // google analytics, fire tracking event
                            ga('send', 'event', 'Reset password', 'Error');
                        }
                    },
                    beforeSend: function () {
                        myform.closest('.modal').find('.progress').show();
                        inputs.prop("disabled", true);
                    },
                    complete  : function () {
                        myform.closest('.modal').find('.progress').hide();
                        inputs.prop("disabled", false);
                    }
                });
            }
        });
    },
    passwordRequestReset: function () {
        $('#passwordRequestForm').validate({
            errorElement  : "p",
            errorClass    : "help-block invalid",
            rules         : {
                email: {
                    required: true,
                    email   : true
                }
            },
            messages      : {
                email: {
                    required: '<i class="mdi-navigation-close"></i>&nbsp;Please enter your email',
                    email   : '<i class="mdi-navigation-close"></i>&nbsp;Please enter a valid email'
                }
            },
            onkeyup       : function (element, event) {
                $(element).valid();
            },
            highlight     : function (element, errorClass, validClass) {
                $(element).removeClass('valid');
                $(element)
                    .closest('div').removeClass('has-success').addClass('has-error');
            },
            errorPlacement: function (error, element) {
                element.after(error);
            },
            success       : function (label, element) {
                label.addClass('valid');
                $(element).closest('div')
                    .removeClass('has-error').addClass('has-success');
            },
            invalidHandler: function (event, validator) {
                var errors = validator.numberOfInvalids();
                if (errors > 0) {
                    Materialize.toast('Please enter valid data!', 4000);
                }
            },
            submitHandler : function (form) {
                var myform = $(form),
                    email  = myform.find('input[name="email"]').val().trim(),
                    inputs = myform.find('input, button');

                myform.find('.help-block').remove();

                $.ajax({
                    url       : '/forgot',
                    type      : 'POST',
                    cache     : false,
                    data      : JSON.stringify({
                        email: email
                    }),
                    success   : function () {
                        // Close signup popup
                        $('#modalPasswordRequest').closeModal();

                        // Redirect user
                        setTimeout(function () {
                            $('#modalPasswordRequestSuccess').openModal();
                        }, 500);

                        // google analytics, fire tracking event
                        ga('send', 'event', 'Reset password request', 'Success');
                    },
                    error     : function (jqXHR, textStatus, errorThrown) {
                        if (jqXHR.status == 400) {
                            Materialize.toast('Bad request!', 4000);
                            // google analytics, fire tracking event
                            ga('send', 'event', 'Reset password request', 'Bad request');
                        }
                        else if (jqXHR.status == 405) {
                            Materialize.toast('User not activated!', 4000);
                            // google analytics, fire tracking event
                            ga('send', 'event', 'Reset password request', 'Not activated');
                        }
                        else {
                            Materialize.toast('Error while sending request!', 4000);
                            // google analytics, fire tracking event
                            ga('send', 'event', 'Reset password request', 'Error');
                        }
                    },
                    beforeSend: function () {
                        myform.closest('.modal').find('.progress').show();
                        inputs.prop("disabled", true);
                    },
                    complete  : function () {
                        myform.closest('.modal').find('.progress').hide();
                        inputs.prop("disabled", false);
                    }
                });
            }
        });
    },

    // Template's Functions
    activeMenuLinks: function () {
        var $links = $('.nav-wrapper').find('ul.right').find('a'),
        url = window.location.href,
        len = url.length;

        $links.closest('li').removeClass('active');

        $links.each(function() {
            var len = $(this).attr('href').length;
            if($(this).attr('href') == url.substr(-len)) {
                $(this).closest('li').addClass('active');
            }
        });
    },
    testimonials: function () {
        $('.slider').slider();
        $('.slider').slider('pause');

        var maxheight = 0 ;

        $('.testimonial').each(function(){
            if ($(this).height() > maxheight ){
                maxheight = $(this).height();
            }
        });
        maxheight += 30;
        $('.slider ul.slides').css('height',maxheight+'px');
        maxheight += 40;
        $('.slider').css('height',maxheight+'px');
        //alert('right '+rightheight+' max'+maxheight);
    },

    teamGrid: function () {
        $('.team-grid').masonry({
            columnWidth: '.col',
            itemSelector: '.col'
        });

        var $teamGrid = $('.team-grid').imagesLoaded( function() {
          // init Masonry after all images have loaded
            $teamGrid.masonry({
                columnWidth: '.col',
                itemSelector: '.col'
            });
        });

        $('.mentors-grid').masonry({
            columnWidth: '.col',
            itemSelector: '.col'
        });

        var $mentorsGrid = $('.mentors-grid').imagesLoaded( function() {
          // init Masonry after all images have loaded
            $mentorsGrid.masonry({
                columnWidth: '.col',
                itemSelector: '.col'
            });
        });
    },
    animations: function () {
        var scroll = $(window).scrollTop();
        if (scroll > 0) {
            $('.wow').css('visibility', 'visible');
            return;
        }

        var wow = new WOW({
            mobile: false
        });

        wow.init();
    },
    sideNav   : function () {
        $('.button-collapse').sideNav({
            closeOnClick: true,
            edge        : 'right'
        });
    },
    scrollTo  : function () {
        $('.scroller').on('click', function (e) {
            e.preventDefault();

            var $link = $(this).attr('href'),
                $top  = $($link).offset().top - $('.navbar-fixed').outerHeight();

            $('html, body').animate({
                scrollTop: $top
            }, 400);
        });
    },
    controlGif 	: function () {
        $('#restartgif').on('click', function (e) {
            e.preventDefault();
            $(this).css('display','none');

            d = new Date();
            $('#addcloudgif').attr("src",'core/images/1-2.add-two-clouds.gif?'+d.getTime());

            setTimeout(function(){
              $('#restartgif').css('display','block');
            }, 2000);
        });

    }
};
