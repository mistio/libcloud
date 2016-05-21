$(function() {
    Mist.init();
});

var Mist = {
    // attributes
    name: null,
    email: null,
    promoUrlToken: null,
    service: null,
    returnTo: null,
    key: null,
    invitoken: '',
    pw_reset: null,
    pw_set: null,
    login: null,
    signup: null,
    path: null,

    // methods
    init: function() {
        this.setDefault();
        this.handleDefault();
        this.setPromos();
        this.handleSocial();
        this.handlePricing();
        this.modalFormsToggle();
        this.register();
        this.requestDemo();
        this.requestPrivateBeta();
        this.requestInfo();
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
        this.makeImgFocus();
        this.blinking();
        this.makeDropdown();
    },
    makeImgFocus: function(){
        $(document).ready(function(){
            $('.materialboxed').materialbox();
        });
    },
    makeDropdown: function(){
        $(document).ready(function(){
            $(".dropdown-button").dropdown();
        });
    },
    // Pass data from backend
    setUserData: function(name, email) {
        Mist.name = name || 'friend';
        Mist.email = email;
        $('.name').text(name);
        $('.email').text(email);
    },
    setDefault: function() {
        // Default variables passed by the backend
        Mist.promoUrlToken = (window.PROMO_TOKEN === undefined) ? null : window.PROMO_TOKEN;
        Mist.service = (window.SERVICE === undefined) ? null : window.SERVICE;
        Mist.returnTo = window.RETURN_TO || window.location.hash;
        Mist.invitoken = Mist._getURLParameter('invitoken');
        Mist.key = Mist._getURLParameter('key');
        Mist.pw_reset = (window.PW_RESET === undefined) ? null : window.PW_RESET;
        Mist.pw_set = (window.PW_SET === undefined) ? null : window.PW_SET;
        Mist.login = (window.LOGIN === undefined) ? null : window.LOGIN;
        Mist.signup = (window.SIGNUP === undefined) ? null : window.SIGNUP;

        if (window.location.search.indexOf('login') != -1) {
            Mist.login = true;
        }

        if (window.location.search.indexOf('register') != -1) {
            Mist.signup = true;
        }
    },
    handleDefault: function() {
        // Handle variables passed by backend accordingly
        if (Mist.pw_reset) {
            setTimeout(function() {
                $('#modalPasswordReset').openModal();
            }, 500);
        }

        if (Mist.pw_set) {
            setTimeout(function() {
                $('#modalPasswordSet').openModal();
            }, 500);
        }

        // This toggles login modal for platform's forced logout
        if (Mist.login || Mist.returnTo) {
            setTimeout(function() {
                $('#modalLogin').openModal();
            }, 500);
        }

        if (Mist.signup) {
            setTimeout(function() {
                $('#modalRegister').openModal();
            }, 500);
        }
    },
    setPromos: function() {
        if (window.location.href.indexOf('pricing') < 0 && Mist.promoUrlToken) {
            $.ajax({
                type: 'GET',
                url: '/promo_codes/' + Mist.promoUrlToken,
                headers: {
                    'cache-control': 'no-cache'
                },
                success: function(data) {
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
        ',
            social_shown = false;

        if (!social_shown) {
            setTimeout(function() {
                // Social Icons
                $('.footer-social').html(social);

                // Tumblr posts
                $('.tumblr-badge-placeholder').removeClass('center').html('<div id="tumblr-badge" class="box-round"><div id="tumblr-header"><h1><a title="mist.io blog" href="http://blog.mist.io" target="_blank">Blog</a></h1></div><div id="tumblr-content"><script type="text/javascript" src="/core/tumblrBadge-1.1.js"></script></div></div>');

                // Tweets
                $('.footer-tweet').removeClass('center').html('<a class="twitter-timeline" data-chrome="nofooter" width="300" height="300" data-dnt="true" href="https://twitter.com/mist_io"  data-widget-id="318318483739918336">Tweets by @mist_io</a><script>!function(d,s,id){var js,fjs=d.getElementsByTagName(s)[0];if(!d.getElementById(id)){js=d.createElement(s);js.id=id;js.src="//platform.twitter.com/widgets.js";fjs.parentNode.insertBefore(js,fjs);}}(document,"script","twitter-wjs");</script><div id="tweet-icon"></div>');
                social_shown = true;
            }, 4000);
        }
    },
    handlePricing: function() {
        $('.plan-get').on('click', function() {
            var plan = $(this).data('plan');

            sessionStorage.setItem('selectedPlan', plan); // Store it to session
            //ga('send', 'event', 'ClickedPlanJS', plan);
            //$('#modalRegister').openModal(); // Click the top signup button
        })
    },

    // Forms Handlers
    showErrors: function(form, message) {
        form
            .find('.error-msg p').html(message).end()
            .find('.error-msg').show(0);
    },
    hideErrors: function(form) {
        form
            .find('.help-block').remove().end()
            .find('.error-msg').hide(0);
    },
    modalFormsToggle: function() {
        // Manipulate Step 1 options
        $('.step1').on('click', 'a', function(e) {
            var path = $(this).data('path');
            Mist.path = path;
            $('.step1').hide(0);
            $('.step2')
                .find('> div').hide(0).end()
                .find('.' + path).show(0).end()
                .show(0).end()
                .find('input').first().focus();
        });

        // Manipulate Step 2 options
        // Manipulate Sign Up with Email Btn
        $('#modalRegister').on('click', '.email-btn', function(e) {
            $(this).closest('.modal-content')
                .find('.step2').hide(0).end()
                .find('.step3').show(0).end()
                .find('.step3 input').first().focus();
        });

        // Manipulate Step 2 options
        // Manipulate Sign Up with Email Btn
        $('#modalRegisterPrivateBeta').on('click', '.email-btn', function(e) {
            console.warn($(this).closest('.modal-content'));
            $(this).closest('.modal-content')
                .find('.step2').hide(0).end()
                .find('.step3').show(0).end()
                .find('.step3 input').first().focus();
        });

        // Manipulate Sign In with Email Btn
        $('#modalLogin').on('click', '.email-btn', function(e) {
            $(this).closest('.modal-content')
                .find('.step1').hide(0).end()
                .find('.step2').show(0).end()
                .find('.step2 input').first().focus();
        });

        // Manipulate forms according to modals lifecycle
        $('.modal-trigger').leanModal({
            // Force focus on first input before modal opens
            // useful only for modals without steps
            ready: function() {
                $('.modal').each(function() {
                    if ($(this).is(':visible')) {
                        $(this).find('input').first().focus();
                    };
                });
            },

            // Reset Everything after modal closes
            complete: function() {
                // Reset forms errors / inputs / info messages
                $('.modal-content')
                    .find('.progress, .error-msg').hide(0).end()
                    .find('input, textarea').val('').removeClass('valid').end()
                    .find('.input-field, .materialize-textarea').removeClass('has-error has-success').end()
                    .find('label').removeClass('active').end()
                    .find('.help-block').remove();

                // Reset Sign Up steps
                $('#modalRegister')
                    .find('.step2, .step3').hide(0).end()
                    .find('.step1').show(0);

                // Reset Sign In steps
                $('#modalLogin')
                    .find('.step2').hide(0).end()
                    .find('.step1').show(0);
            }
        });

        // Prevent dark layer below terms modal
        $('.trigger-terms').leanModal({
            opacity: 0
        });

        // Hide generic error message on top of our forms
        $('.error-msg').on('click', 'a', function() {
            $(this).closest('.error-msg').hide(0);
        });
    },
    register: function() {

        /* Signup with Google */
        $('.signup-gl').click(function() {
            var url = "./social_auth/login/google-oauth2";
            $(location).attr('href', url);
        });

        /* Signup with GitHub */
        $('.signup-gt').click(function() {
            var url = "./social_auth/login/github";
            $(location).attr('href', url);
        });

        $.validator.addMethod("customRequired", function(value, element, params) {
            return value.trim().length > 0;
        }, $.validator.format('<i class="mdi-navigation-close"></i>&nbsp;Please enter your name'));

        $('#registerForm').validate({
            errorElement: "p",
            errorClass: "help-block invalid",
            rules: {
                name: {
                    customRequired: true
                },
                email: {
                    required: true,
                    email: true
                }
            },
            messages: {
                email: {
                    required: '<i class="mdi-navigation-close"></i>&nbsp;Please enter your email',
                    email: '<i class="mdi-navigation-close"></i>&nbsp;Please enter a valid email address'
                }
            },
            onkeyup: function(element, event) {
                $(element).valid();
            },
            highlight: function(element, errorClass, validClass) {
                $(element).removeClass('valid');
                $(element)
                    .closest('div').removeClass('has-success').addClass('has-error');
            },
            errorPlacement: function(error, element) {
                element.after(error);
            },
            success: function(label, element) {
                label.addClass('valid');
                $(element).closest('div')
                    .removeClass('has-error').addClass('has-success');
            },
            invalidHandler: function(event, validator) {
                var errors = validator.numberOfInvalids();
                if (errors > 0) {
                    Mist.showErrors($('#registerForm'), 'Please enter valid data!');
                }
            },
            submitHandler: function(form) {
                var myform = $(form),
                    name = myform.find('input[name="name"]').val().trim(),
                    email = myform.find('input[name="email"]').val().trim(),
                    inputs = myform.find('input, button'),
                    token = Mist.promoUrlToken,
                    selected_plan = sessionStorage.getItem('selectedPlan'),
                    request_demo = Mist.path == 'demo';

                Mist.hideErrors(myform);

                $.ajax({
                    url: '/register',
                    type: 'POST',
                    headers: {
                        'Csrf-Token': CSRF_TOKEN
                    },
                    cache: false,
                    data: JSON.stringify({
                        name: name,
                        email: email,
                        token: token,
                        selected_plan: selected_plan,
                        request_demo: request_demo
                    }),
                    success: function(data) {
                        // Close signup popup
                        $('#modalRegister').find('.modal-close').trigger('click');

                        // Set Mist user data
                        Mist.setUserData(name, email);

                        // Redirect user
                        setTimeout(function() {
                            var title = data.msg.toLowerCase().indexOf('demo') != -1 ? 'Thanks for requesting a demo' : 'Thanks for signing up';
                            $('#modalSuccess')
                                .find('.modal-title h5').text(title).end()
                                .find('.modal-content').html('<p>' + data.msg + '</p>').end()
                                .openModal();
                        }, 500);

                        // google analytics, fire tracking event
                        ga('send', 'event', 'RegisterJS', 'Success');

                        //mixpanel tracking event
                        mixpanel.track('Clicked Register button');
                        if (name.split(" ").length == 1) {
                            last_name = "";
                        } else {
                            last_name = name.split(" ")[1];
                        }
                        mixpanel.people.set({
                            '$email': email,
                            '$first_name': name.split(" ")[0],
                            '$last_name': last_name,
                            'Status': 'Pending',
                            'Registration date': new Date()
                        });
                        mixpanel.alias(data.user_id);
                    },
                    error: function(jqXHR) {
                        // Show errors
                        if (jqXHR.status == 409) {
                            Mist.showErrors(myform, 'Already registered!');
                        } else if (jqXHR.status == 400) {
                            Mist.showErrors(myform, jqXHR.responseText);
                        } else if (jqXHR.status == 405) {
                            Mist.showErrors(myform, 'Email provider is banned!');
                        } else {
                            Mist.showErrors(myform, 'Error while sending request!');
                        }
                    },
                    beforeSend: function() {
                        myform.closest('.modal').find('.progress').show();
                        inputs.prop("disabled", true);
                    },
                    complete: function() {
                        myform.closest('.modal').find('.progress').hide();
                        inputs.prop("disabled", false);
                    }
                });
            }
        });
    },
    requestDemo: function() {
        $.validator.addMethod("customRequired", function(value, element, params) {
            return value.trim().length > 0;
        }, $.validator.format('<i class="mdi-navigation-close"></i>&nbsp;Please enter your name'));

        $('#demoForm').validate({
            errorElement: "p",
            errorClass: "help-block invalid",
            rules: {
                name: {
                    customRequired: true
                },
                email: {
                    required: true,
                    email: true
                }
            },
            messages: {
                email: {
                    required: '<i class="mdi-navigation-close"></i>&nbsp;Please enter your email',
                    email: '<i class="mdi-navigation-close"></i>&nbsp;Please enter a valid email address'
                }
            },
            onkeyup: function(element, event) {
                $(element).valid();
            },
            highlight: function(element, errorClass, validClass) {
                $(element).removeClass('valid');
                $(element)
                    .closest('div').removeClass('has-success').addClass('has-error');
            },
            errorPlacement: function(error, element) {
                element.after(error);
            },
            success: function(label, element) {
                label.addClass('valid');
                $(element).closest('div')
                    .removeClass('has-error').addClass('has-success');
            },
            invalidHandler: function(event, validator) {
                var errors = validator.numberOfInvalids();
                if (errors > 0) {
                    Mist.showErrors($('#demoForm'), 'Please enter valid data!');
                }
            },
            submitHandler: function(form) {
                var myform = $(form),
                    name = myform.find('input[name="name"]').val().trim(),
                    email = myform.find('input[name="email"]').val().trim(),
                    inputs = myform.find('input, button'),
                    request_demo = Mist.path == 'demo';

                Mist.hideErrors(myform);

                $.ajax({
                    url: '/register',
                    type: 'POST',
                    headers: {
                        'Csrf-Token': CSRF_TOKEN
                    },
                    cache: false,
                    data: JSON.stringify({
                        name: name,
                        email: email,
                        request_demo: request_demo
                    }),
                    success: function(data) {
                        // Close signup popup
                        $('#modalRegister').find('.modal-close').trigger('click');

                        // Set Mist user data
                        Mist.setUserData(name, email);

                        // Redirect user
                        setTimeout(function() {
                            var title = data.msg.toLowerCase().indexOf('demo') != -1 ? 'Thanks for requesting a demo' : 'Thanks for signing up';
                            $('#modalSuccess')
                                .find('.modal-title h5').text(title).end()
                                .find('.modal-content').html('<p>' + data.msg + '</p>').end()
                                .openModal();
                        }, 500);

                        // // google analytics, fire tracking event
                        // ga('send', 'event', 'RegisterJS', 'Success');
                        //
                        // //mixpanel tracking event
                        // mixpanel.track('Clicked Register button');
                        // if (name.split(" ").length == 1) {
                        //     last_name = "";
                        // } else {
                        //     last_name = name.split(" ")[1];
                        // }
                        // mixpanel.people.set({
                        //     '$email': email,
                        //     '$first_name': name.split(" ")[0],
                        //     '$last_name': last_name,
                        //     'Status': 'Pending',
                        //     'Registration date': new Date()
                        // });
                        // mixpanel.alias(email);
                    },
                    error: function(jqXHR) {
                        // Show errors
                        if (jqXHR.status == 409) {
                            Mist.showErrors(myform, 'Already registered!');
                        } else if (jqXHR.status == 400) {
                            Mist.showErrors(myform, jqXHR.responseText);
                        } else if (jqXHR.status == 405) {
                            Mist.showErrors(myform, 'Email provider is banned!');
                        } else {
                            Mist.showErrors(myform, 'Error while sending request!');
                        }
                    },
                    beforeSend: function() {
                        myform.closest('.modal').find('.progress').show();
                        inputs.prop("disabled", true);
                    },
                    complete: function() {
                        myform.closest('.modal').find('.progress').hide();
                        inputs.prop("disabled", false);
                    }
                });
            }
        });
    },
    requestPrivateBeta: function() {
        $.validator.addMethod("customRequired", function(value, element, params) {
            return value.trim().length > 0;
        }, $.validator.format('<i class="mdi-navigation-close"></i>&nbsp;Please enter your name'));

        $('#registerPrivateBetaForm').validate({
            errorElement: "p",
            errorClass: "help-block invalid",
            rules: {
                name: {
                    customRequired: true
                },
                email: {
                    required: true,
                    email: true
                }
            },
            messages: {
                email: {
                    required: '<i class="mdi-navigation-close"></i>&nbsp;Please enter your email',
                    email: '<i class="mdi-navigation-close"></i>&nbsp;Please enter a valid email address'
                }
            },
            onkeyup: function(element, event) {
                $(element).valid();
            },
            highlight: function(element, errorClass, validClass) {
                $(element).removeClass('valid');
                $(element)
                    .closest('div').removeClass('has-success').addClass('has-error');
            },
            errorPlacement: function(error, element) {
                element.after(error);
            },
            success: function(label, element) {
                label.addClass('valid');
                $(element).closest('div')
                    .removeClass('has-error').addClass('has-success');
            },
            invalidHandler: function(event, validator) {
                var errors = validator.numberOfInvalids();
                if (errors > 0) {
                    Mist.showErrors($('#registerPrivateBetaForm'), 'Please enter valid data!');
                }
            },
            submitHandler: function(form) {
                var myform = $(form),
                    name = myform.find('input[name="name"]').val().trim(),
                    email = myform.find('input[name="email"]').val().trim(),
                    inputs = myform.find('input, button'),
                    request_demo = Mist.path == 'orchestration';

                Mist.hideErrors(myform);

                $.ajax({
                    url: '/register',
                    type: 'POST',
                    headers: {
                        'Csrf-Token': CSRF_TOKEN
                    },
                    cache: false,
                    data: JSON.stringify({
                        name: name,
                        email: email,
                        request_beta: true,
                        request_demo: false
                    }),
                    success: function(data) {
                        // Close signup popup
                        $('#modalRegisterPrivateBeta').find('.modal-close').trigger('click');

                        // Set Mist user data
                        Mist.setUserData(name, email);

                        // Redirect user
                        setTimeout(function() {
                            var title = 'Thanks for signing up';
                            $('#modalSuccess')
                                .find('.modal-title h5').text(title).end()
                                .find('.modal-content').html('<p>' + data.msg + '</p>').end()
                                .openModal();
                        }, 500);

                        // // google analytics, fire tracking event
                        // ga('send', 'event', 'RegisterJS', 'Success');
                        //
                        // //mixpanel tracking event
                        // mixpanel.track('Clicked Register button');
                        // if (name.split(" ").length == 1) {
                        //     last_name = "";
                        // } else {
                        //     last_name = name.split(" ")[1];
                        // }
                        // mixpanel.people.set({
                        //     '$email': email,
                        //     '$first_name': name.split(" ")[0],
                        //     '$last_name': last_name,
                        //     'Status': 'Pending',
                        //     'Registration date': new Date()
                        // });
                        // mixpanel.alias(email);
                    },
                    error: function(jqXHR) {
                        // Show errors
                        if (jqXHR.status == 409) {
                            Mist.showErrors(myform, 'Already registered!');
                        } else if (jqXHR.status == 400) {
                            Mist.showErrors(myform, jqXHR.responseText);
                        } else if (jqXHR.status == 405) {
                            Mist.showErrors(myform, 'Email provider is banned!');
                        } else {
                            Mist.showErrors(myform, 'Error while sending request!');
                        }
                    },
                    beforeSend: function() {
                        myform.closest('.modal').find('.progress').show();
                        inputs.prop("disabled", true);
                    },
                    complete: function() {
                        myform.closest('.modal').find('.progress').hide();
                        inputs.prop("disabled", false);
                    }
                });
            }
        });
    },
    requestInfo: function() {
        $.validator.addMethod("customRequired", function(value, element, params) {
            return value.trim().length > 0;
        }, $.validator.format('<i class="mdi-navigation-close"></i>&nbsp;Please enter your name'));

        $('#requestInfoForm').validate({
            errorElement: "p",
            errorClass: "help-block invalid",
            rules: {
                name: {
                    customRequired: true
                },
                details: {
                    customRequired: true
                }
            },
            messages: {
                details: {
                    customRequired: '<i class="mdi-navigation-close"></i>&nbsp;Please enter your contact details'
                }
            },
            onkeyup: function(element, event) {
                $(element).valid();
            },
            highlight: function(element, errorClass, validClass) {
                $(element).removeClass('valid');
                $(element)
                    .closest('div').removeClass('has-success').addClass('has-error');
            },
            errorPlacement: function(error, element) {
                element.after(error);
            },
            success: function(label, element) {
                label.addClass('valid');
                $(element).closest('div')
                    .removeClass('has-error').addClass('has-success');
            },
            invalidHandler: function(event, validator) {
                var errors = validator.numberOfInvalids();
                if (errors > 0) {
                    Mist.showErrors($('#requestInfoForm'), 'Please enter valid data!');
                }
            },
            submitHandler: function(form) {
                var myform = $(form),
                    name = myform.find('input[name="name"]').val().trim(),
                    details = myform.find('textarea[name="details"]').val().trim(),
                    comments = myform.find('textarea[name="comments"]').val().trim(),
                    inputs = myform.find('input, button');

                Mist.hideErrors(myform);

                $.ajax({
                    url: '/request-info',
                    type: 'POST',
                    headers: {
                        'Csrf-Token': CSRF_TOKEN
                    },
                    cache: false,
                    data: JSON.stringify({
                        name: name,
                        details: details,
                        comments: comments
                    }),
                    success: function(data) {
                        // Close signup popup
                        $('#modalRequestInfo').find('.modal-close').trigger('click');

                        // Redirect user
                        setTimeout(function() {
                            var title = 'Thanks',
                            content = 'Thank you for your interest. We will contact you within 24h.';
                            $('#modalSuccess')
                                .find('.modal-title h5').text(title).end()
                                .find('.modal-content').html('<p>' + content + '</p>').end()
                                .openModal();
                        }, 500);
                    },
                    error: function(jqXHR) {
                        // Show errors
                        Mist.showErrors(myform, 'Error while sending request!');
                    },
                    beforeSend: function() {
                        myform.closest('.modal').find('.progress').show();
                        inputs.prop("disabled", true);
                    },
                    complete: function() {
                        myform.closest('.modal').find('.progress').hide();
                        inputs.prop("disabled", false);
                    }
                });
            }
        });
    },
    signin: function() {

        /* Signup with Google */
        $('.signin-gl').click(function() {
            var url = "./social_auth/login/google-oauth2";
            $(location).attr('href', url);
        });

        /* Signup with GitHub */
        $('.signin-gt').click(function() {
            var url = "./social_auth/login/github";
            $(location).attr('href', url);
        });

        $('#loginForm').validate({
            errorElement: "p",
            errorClass: "help-block invalid",
            rules: {
                email: {
                    email: true,
                    required: true
                },
                password: {
                    required: true
                }
            },
            messages: {
                email: {
                    email: '<i class="mdi-navigation-close"></i>&nbsp;Please enter a valid email',
                    required: '<i class="mdi-navigation-close"></i>&nbsp;Please enter your email'
                },
                password: {
                    required: '<i class="mdi-navigation-close"></i>&nbsp;Please enter your password'
                }
            },
            onkeyup: function(element, event) {
                $(element).valid();
            },
            highlight: function(element, errorClass, validClass) {
                $(element).removeClass('valid');
                $(element)
                    .closest('div').removeClass('has-success').addClass('has-error');
            },
            errorPlacement: function(error, element) {
                element.after(error);
            },
            success: function(label, element) {
                label.addClass('valid');
                $(element).closest('div')
                    .removeClass('has-error').addClass('has-success');
            },
            invalidHandler: function(event, validator) {
                var errors = validator.numberOfInvalids();
                if (errors > 0) {
                    Mist.showErrors($('#loginForm'), 'Please enter valid data!');
                }
            },
            submitHandler: function(form) {
                var myform = $(form),
                    email = myform.find('input[name="email"]').val().trim(),
                    password = myform.find('input[name="password"]').val().trim(),
                    inputs = myform.find('input, button'),
                    service = Mist.service,
                    returnTo = Mist.returnTo,
                    invitoken = Mist.invitoken;

                Mist.hideErrors(myform);

                $.ajax({
                    url: '/login',
                    type: 'POST',
                    headers: {
                        'Csrf-Token': CSRF_TOKEN
                    },
                    cache: false,
                    data: JSON.stringify({
                        email: email,
                        password: password,
                        service: service,
                        return_to: returnTo,
                        invitoken: invitoken
                    }),
                    success: function(data) {
                        sessionStorage.setItem('promo', null);

                        // Redirect user
                        if (returnTo) {
                            window.location.reload();
                        } else if (data.redirect) {
                            window.location = data.redirect;
                        } else {
                            window.location = '/';
                        }

                        // google analytics, fire tracking event
                        ga('send', 'event', 'LoginJS', 'Success');
                    },
                    error: function(jqXHR) {
                        if (jqXHR.status == 401) {
                            Mist.showErrors(myform, 'Authentication failed!');
                        } else {
                            Mist.showErrors(myform, jqXHR.responseText);
                        }
                    },
                    beforeSend: function() {
                        myform.closest('.modal').find('.progress').show();
                        inputs.prop("disabled", true);
                    },
                    complete: function() {
                        myform.closest('.modal').find('.progress').hide();
                        inputs.prop("disabled", false);
                    }
                });
            }
        });
    },
    passwordSet: function() {
        $.validator.addMethod("regex1", function(value, element, params) {
            var regex = /([0-9])/;

            return regex.test(value);
        }, $.validator.format('<i class="mdi-navigation-close"></i>&nbsp;Your password should contain at least one number'));

        $.validator.addMethod("regex2", function(value, element, params) {
            var regex = /([A-Za-z])/;

            return regex.test(value);
        }, $.validator.format('<i class="mdi-navigation-close"></i>&nbsp;Your password should contain at least one alphabetic character'));

        $.validator.addMethod("regex3", function(value, element, params) {
            var regex = /([~@!#$%^&\*()\-_=+{}[\]<>?!,])/;

            return regex.test(value);
        }, $.validator.format('<i class="mdi-navigation-close"></i>&nbsp;Your password should contain at least one special character'));

        $('#passwordSetForm').validate({
            errorElement: "p",
            errorClass: "help-block invalid",
            rules: {
                password: {
                    required: true,
                    regex1: true,
                    regex2: true,
                    regex3: true,
                    minlength: 7
                },
                confirm_password: {
                    required: true,
                    equalTo: "#password"
                }
            },
            messages: {
                password: {
                    required: '<i class="mdi-navigation-close"></i>&nbsp;Please enter your password',
                    minlength: '<i class="mdi-navigation-close"></i>&nbsp;Password should contain at least 7 characters'
                },
                confirm_password: {
                    required: '<i class="mdi-navigation-close"></i>&nbsp;Please enter your password again',
                    equalTo: '<i class="mdi-navigation-close"></i>&nbsp;Passwords do not match'
                }
            },
            onkeyup: function(element, event) {
                $(element).valid();
            },
            highlight: function(element, errorClass, validClass) {
                $(element).removeClass('valid');
                $(element)
                    .closest('div').removeClass('has-success').addClass('has-error');
            },
            errorPlacement: function(error, element) {
                element.after(error);
            },
            success: function(label, element) {
                label.addClass('valid');
                $(element).closest('div')
                    .removeClass('has-error').addClass('has-success');
            },
            invalidHandler: function(event, validator) {
                var errors = validator.numberOfInvalids();
                if (errors > 0) {
                    Mist.showErrors($('#passwordSetForm'), 'Please enter valid data!');
                }
            },
            submitHandler: function(form) {
                var myform = $(form),
                    password = myform.find('input[name="password"]').val().trim(),
                    key = Mist.key,
                    invitoken = Mist.invitoken,
                    inputs = myform.find('input, button');

                Mist.hideErrors(myform);

                $.ajax({
                    url: '/set_password',
                    type: 'POST',
                    headers: {
                        'Csrf-Token': CSRF_TOKEN
                    },
                    cache: false,
                    data: JSON.stringify({
                        password: password,
                        key: key,
                        invitoken: invitoken
                    }),
                    success: function(data) {
                        sessionStorage.clear();
                        sessionStorage.setItem('data', JSON.stringify(data));

                        var planAllowsRedirection = true;
                        var planRequiresRedirection = false;
                        if (data.selectedPlan && (data.selectedPlan != 'Lite' && data.selectedPlan != 'Trial')) {
                            planRequiresRedirection = true;
                        }
                        if ((data.sendToPurchase || planRequiresRedirection) && planAllowsRedirection) {
                            window.location = '/account';
                        } else {
                            window.location = '/';
                        }

                        mixpanel.track('Succesfully set password');
                    },
                    error: function(jqXHR) {

                        // Show errors
                        if (jqXHR.status == 400) {
                            Mist.showErrors(myform, 'Bad request!');
                        } else if (jqXHR.status == 405) {
                            Mist.showErrors(myform, 'User not activated!');
                        } else {
                            Mist.showErrors(myform, 'Error while sending request!');
                        }
                    },
                    beforeSend: function() {
                        myform.closest('.modal').find('.progress').show();
                        inputs.prop("disabled", true);
                    },
                    complete: function() {
                        myform.closest('.modal').find('.progress').hide();
                        inputs.prop("disabled", false);
                    }
                });
            }
        });
    },
    passwordReset: function() {
        $.validator.addMethod("regex1", function(value, element, params) {
            var regex = /([0-9])/;

            return regex.test(value);
        }, $.validator.format('<i class="mdi-navigation-close"></i>&nbsp;Your password should contain at least one number'));

        $.validator.addMethod("regex2", function(value, element, params) {
            var regex = /([A-Za-z])/;

            return regex.test(value);
        }, $.validator.format('<i class="mdi-navigation-close"></i>&nbsp;Your password should contain at least one alphabetic character'));

        $.validator.addMethod("regex3", function(value, element, params) {
            var regex = /([~@!#$%^&\*()\-_=+{}[\]<>?!,])/;

            return regex.test(value);
        }, $.validator.format('<i class="mdi-navigation-close"></i>&nbsp;Your password should contain at least one special character'));

        $('#passwordResetForm').validate({
            errorElement: "p",
            errorClass: "help-block invalid",
            rules: {
                password: {
                    required: true,
                    regex1: true,
                    regex2: true,
                    regex3: true,
                    minlength: 7
                },
                confirm_password: {
                    required: true,
                    equalTo: "#reset_password"
                }
            },
            messages: {
                password: {
                    required: '<i class="mdi-navigation-close"></i>&nbsp;Please enter your password',
                    minlength: '<i class="mdi-navigation-close"></i>&nbsp;Password should contain at least 7 characters'
                },
                confirm_password: {
                    required: '<i class="mdi-navigation-close"></i>&nbsp;Please enter your password again',
                    equalTo: '<i class="mdi-navigation-close"></i>&nbsp;Passwords do not match'
                }
            },
            onkeyup: function(element, event) {
                $(element).valid();
            },
            highlight: function(element, errorClass, validClass) {
                $(element).removeClass('valid');
                $(element)
                    .closest('div').removeClass('has-success').addClass('has-error');
            },
            errorPlacement: function(error, element) {
                element.after(error);
            },
            success: function(label, element) {
                label.addClass('valid');
                $(element).closest('div')
                    .removeClass('has-error').addClass('has-success');
            },
            invalidHandler: function(event, validator) {
                var errors = validator.numberOfInvalids();
                if (errors > 0) {
                    Mist.showErrors($('#passwordResetForm'), 'Please enter valid data!');
                }
            },
            submitHandler: function(form) {
                var myform = $(form),
                    password = myform.find('input[name="password"]').val().trim(),
                    key = Mist.key,
                    invitoken = Mist.invitoken,
                    inputs = myform.find('input, button');

                Mist.hideErrors(myform);

                $.ajax({
                    url: '/reset_password',
                    type: 'POST',
                    headers: {
                        'Csrf-Token': CSRF_TOKEN
                    },
                    cache: false,
                    data: JSON.stringify({
                        password: password,
                        key: key,
                        invitoken: invitoken
                    }),
                    success: function() {
                        // Close popup
                        $('#modalPasswordReset').closeModal();

                        window.location.href = '/';
                    },
                    error: function(jqXHR) {
                        // Show errors
                        if (jqXHR.status == 400) {
                            Mist.showErrors(myform, 'Bad request!');
                        } else if (jqXHR.status == 405) {
                            Mist.showErrors(myform, 'User not activated!');
                        } else {
                            Mist.showErrors(myform, 'Error while sending request!');
                        }
                    },
                    beforeSend: function() {
                        myform.closest('.modal').find('.progress').show();
                        inputs.prop("disabled", true);
                    },
                    complete: function() {
                        myform.closest('.modal').find('.progress').hide();
                        inputs.prop("disabled", false);
                    }
                });
            }
        });
    },
    passwordRequestReset: function() {
        $('#passwordRequestForm').validate({
            errorElement: "p",
            errorClass: "help-block invalid",
            rules: {
                email: {
                    required: true,
                    email: true
                }
            },
            messages: {
                email: {
                    required: '<i class="mdi-navigation-close"></i>&nbsp;Please enter your email',
                    email: '<i class="mdi-navigation-close"></i>&nbsp;Please enter a valid email'
                }
            },
            onkeyup: function(element, event) {
                $(element).valid();
            },
            highlight: function(element, errorClass, validClass) {
                $(element).removeClass('valid');
                $(element)
                    .closest('div').removeClass('has-success').addClass('has-error');
            },
            errorPlacement: function(error, element) {
                element.after(error);
            },
            success: function(label, element) {
                label.addClass('valid');
                $(element).closest('div')
                    .removeClass('has-error').addClass('has-success');
            },
            invalidHandler: function(event, validator) {
                var errors = validator.numberOfInvalids();
                if (errors > 0) {
                    Mist.showErrors($('#passwordRequestForm'), 'Please enter valid data!');
                }
            },
            submitHandler: function(form) {
                var myform = $(form),
                    email = myform.find('input[name="email"]').val().trim(),
                    inputs = myform.find('input, button');

                Mist.hideErrors(myform);

                $.ajax({
                    url: '/forgot',
                    type: 'POST',
                    headers: {
                        'Csrf-Token': CSRF_TOKEN
                    },
                    cache: false,
                    data: JSON.stringify({
                        email: email
                    }),
                    success: function() {
                        // Close signup popup
                        $('#modalPasswordRequest').closeModal();

                        // Redirect user
                        setTimeout(function() {
                            $('#modalPasswordRequestSuccess').openModal();
                        }, 500);
                    },
                    error: function(jqXHR, textStatus, errorThrown) {
                        if (jqXHR.status == 400) {
                            Mist.showErrors(myform, 'Bad request!');
                        } else if (jqXHR.status == 405) {
                            Mist.showErrors(myform, 'User not activated!');
                        } else {
                            Mist.showErrors(myform, 'Error while sending request!');
                        }
                    },
                    beforeSend: function() {
                        myform.closest('.modal').find('.progress').show();
                        inputs.prop("disabled", true);
                    },
                    complete: function() {
                        myform.closest('.modal').find('.progress').hide();
                        inputs.prop("disabled", false);
                    }
                });
            }
        });
    },

    // Template's Functions
    activeMenuLinks: function() {
        var $links = $('.nav-wrapper').find('ul.right').find('a'),
            url = window.location.href,
            len = url.length;

        $links.closest('li').removeClass('active');

        $links.each(function() {
            var len = $(this).attr('href').length;
            if ($(this).attr('href') == url.substr(-len)) {
                $(this).closest('li').addClass('active');
            }
        });
    },
    testimonials: function() {
        $('.slider').slider();
        $('.slider').slider('pause');

        var maxheight = 0;

        $('.testimonial').each(function() {
            if ($(this).height() > maxheight) {
                maxheight = $(this).height();
            }
        });
        maxheight += 30;
        $('.slider ul.slides').css('height', maxheight + 'px');
        maxheight += 40;
        $('.slider').css('height', maxheight + 'px');
        //alert('right '+rightheight+' max'+maxheight);
    },

    teamGrid: function() {
        $('.team-grid').masonry({
            columnWidth: '.col',
            itemSelector: '.col'
        });

        var $teamGrid = $('.team-grid').imagesLoaded(function() {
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

        var $mentorsGrid = $('.mentors-grid').imagesLoaded(function() {
            // init Masonry after all images have loaded
            $mentorsGrid.masonry({
                columnWidth: '.col',
                itemSelector: '.col'
            });
        });
    },
    animations: function() {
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
    sideNav: function() {
        $('.button-collapse').sideNav({
            closeOnClick: true,
            edge: 'right'
        });
    },
    scrollTo: function() {
        $('.scroller').on('click', function(e) {
            e.preventDefault();

            var $link = $(this).attr('href'),
                $top = $($link).offset().top - $('.navbar-fixed').outerHeight();

            $('html, body').animate({
                scrollTop: $top
            }, 400);
        });
    },
    controlGif: function() {
        $('#restartgif').on('click', function(e) {
            e.preventDefault();
            $(this).css('display', 'none');

            d = new Date();
            $('#addcloudgif').attr("src", 'core/images/1-2.add-two-clouds.gif?' + d.getTime());

            setTimeout(function() {
                $('#restartgif').css('display', 'block');
            }, 2000);
        });

    },
    blinking: function() {
        $(".typed").typed({
            strings: ["clouds", "servers", "containers", "keys", "scripts"],
            typeSpeed: 100,
            backSpeed: 70,
            backDelay: 700,
            loop: false,
            cursorChar: "| "
        });
    },
    _getURLParameter: function(name) {
        return decodeURIComponent((new RegExp('[?|&]' + name + '=' + '([^&;]+?)(&|#|;|$)').exec(location.search) || [, ""])[1].replace(/\+/g, '%20')) || '';
    }
};
