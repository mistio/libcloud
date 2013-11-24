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
    
    
    var social = '  <div class="social-element geeklist">\
                        <a href="javascript:document.getElementsByTagName(\'body\')[0].appendChild(document.createElement(\'script\')).setAttribute(\'src\',\'//geekli.st/javascript/bookmarklet/bookmarklet.js\')"><img src="//geekli.st/images/assets/GeekIt_wFace.png"></a>\
                    </div>\
                    <div class="social-element facebook">\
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
                    <div class="social-element angelist">\
                        <a data-mode="view" href="https://angel.co/mist-io?follow=1&type=Startup&id=162647"></a>\
                        <script src="https://angel.co/javascripts/embed.js" type="text/javascript"></script>\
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
    
    try{
        if (!$.browser.msie) {
            toggleLEDs();
        }
    } catch(e){}
        
});


$(document).ready(function() {

    /**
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
        var newText = 'Sign up with ' + promo.discount + '% off';
        $('#top-signup-button').text(newText);
        $('#header-sections a').eq(0).text(newText);
        $('#pricing-signup-button').text(newText);
    }
    
    
    $('#login .modal-header a.ui-btn').click(function(){
        window.location='/';
    });

	var headerHeight = $('#header').outerHeight(true),
		focusOffset = headerHeight + $(window).height() / 4;

    $('.modal-backdrop').click(function(){return False;});

	// Scale header a bit
	var headerPad = parseInt($('.header-item').css('padding-top'), 10);

	$(window).scroll(function() {
		var subv = Math.max(0, Math.min(10, $(document).scrollTop())) * 0.5;
		$('.header-item').add('.header-title').css({'padding-top': headerPad - subv, 'padding-bottom': headerPad - subv});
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

	//
	// Signup modal behavior.
	//
	
	function validateSignupData() {
        var mail = $('#email').val();
        var name = $('#name').val();
        var company_name = $('#company_name').val();
        var numberofservers = $('#number_of_servers').val();
        if (validateEmail(mail) && name && company_name && numberofservers) {
            $('#signup-button').button('enable');
        } else {
            $('#signup-button').button('disable');
        }
	}
	$(document).on('keyup change click', '#signup .modal-body input', function() {
        validateSignupData();
	});
	$(document).on('change', '#signup .modal-body select', function() {
	    validateSignupData();
	});

    $(document).on('keyup change click', '#pwreset .modal-body input', function() {
        var pass1 = $("#pwreset input[name='password']").val();
        var pass2 = $("#pwreset input[name='password_confirm']").val();
        if (pass1.length && pass1==pass2) {
            $('#pwreset .modal-footer input').button('enable');
        } else {
            $('#pwreset .modal-footer input').button('disable');
        }
    });

    $(document).on('keyup change click', '#pwset .modal-body input', function() {
        var pass1 = $("#pwset input[name='password']").val();
        var pass2 = $("#pwset input[name='password_confirm']").val();
        if (pass1.length && pass1==pass2) {
            $('#pwset .modal-footer input').button('enable');
        } else {
            $('#pwset .modal-footer input').button('disable');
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
            if (pass1.length < 6) {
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
                    data: 'password=' + pass1+'&password_confirm='+pass2+'&key='+pwreset_key,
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

    //TODO: DRY!make more generic and merge pwset and pwreset
    // Set password client-side mail validation
    $('#pwset .modal-footer input').click(function(e) {
        // fire Activation tracking event
        _gaq.push(['_trackEvent', 'Activation', 'Success']);
        var $this = $(this),
            inputfield = $('#pwset .modal-body input'),
            loader = $('#pwset .modal-footer .ajax-loader'),
            ajaxerror = $('#pwset .modal-footer .ajax-error');
        e.preventDefault();
        e.stopPropagation();
        if (!$this.hasClass('disabled')) {
            var pass1 = $("#pwset input[name='password']").val();
            var pass2 = $("#pwset input[name='password_confirm']").val();
            if (pass1.length < 6) {
                ajaxerror.text('Password too short').show();
            } else if (((!(pass1.match(/([0-9])/))) && (!(pass1.match(/([!,%,&,@,#,$,^,*,?,_,~])/)))) || (!(pass1.match(/([a-zA-Z])/)))) {
                ajaxerror.text('Password strengh too low').show();
            } else {
                $this.addClass('disabled');
                inputfield.attr('disabled', true);
                loader.fadeIn(200);
                var mail = inputfield.val();
                var pwset_key = document.location.search.split('?key=')[1];
                $.ajax({
                    type: 'POST',
                    data: 'password=' + encodeURIComponent(pass1)+'&password_confirm='+encodeURIComponent(pass2)+'&key='+pwset_key,
                    url: '/set_password',
                    headers: {'cache-control': 'no-cache'},
                    success: function(data) {
                        loader.fadeOut(200);
                        $this.removeClass('disabled');
                        inputfield.attr('disabled', false);
                        ajaxerror.text('Success!').show();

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
                    }
                });
            }
        }
    });

    // Register client-side mail validation
    $('#signup-button').click(function(e) {
        var $this = $(this),
            mailfield = $('#signup .modal-body #email'),
            loader = $('#signup .modal-footer .ajax-loader'),
            ajaxerror = $('#signup .modal-footer .ajax-error');
        e.preventDefault();
        e.stopPropagation();
        var name = $('#name').val();
        var company_name = $('#company_name').val();
        var numberofservers = $('#number_of_servers').val();
        if (!$this.hasClass('disabled')) {
            $this.addClass('disabled');
            mailfield.attr('disabled', true);
            loader.fadeIn(200);
            var mail = mailfield.val();
            $.ajax({
                type: 'POST',
                data: {'email': mail,
                       'name': name,
                       'company_name': company_name,
                       'number_of_servers': numberofservers,
                       'selected_plan': sessionStorage.getItem('selectedPlan'),
                       'token': promoUrlToken,
                },
                url: '/register',
                headers: { 'cache-control': 'no-cache' },
                    success: function(data) {
                        loader.fadeOut(200);
                        $this.removeClass('disabled');
                        mailfield.attr('disabled', false);
                        $('#signup').dialog('close');
                        setTimeout("$.mobile.changePage('#success-signup','none');",300);
                        // google analytics, fire tracking event
                        _gaq.push(['_trackEvent', 'Register', 'Success']);
                    },
                    error: function(jqXHR, textStatus, errorThrown) {
                        loader.hide();
                        $this.removeClass('disabled');
                        mailfield.attr('disabled', false);
                        if (jqXHR.status == 302){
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
                }
            });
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

    // Forgot password client-side mail validation
    $('#forgot .modal-footer input').click(function(e) {
        var $this = $(this),
            inputfield = $('#forgot .modal-body input'),
            loader = $('#forgot .modal-footer .ajax-loader'),
            ajaxerror = $('#forgot .modal-footer .ajax-error');
        e.preventDefault();
        e.stopPropagation();
        if (!$this.hasClass('disabled')) {
            $this.addClass('disabled');
            inputfield.attr('disabled', true);
            loader.fadeIn(200);
            var mail = inputfield.val();
            $.ajax({
                type: "POST",
                data: 'email=' + mail,
                url: '/forgot',
                headers: { "cache-control": "no-cache" },
                success: function(data) {
                    loader.fadeOut(200);
                    $this.removeClass('disabled');
                    inputfield.attr('disabled', false);
                    $('#forgot').dialog('close');
                    setTimeout("$.mobile.changePage('#success-forgot','none');",300);
                    // google analytics, fire tracking event
                    _gaq.push(['_trackEvent', 'Forgot', 'Success']);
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
                       _gaq.push(['_trackEvent', 'Forgot', 'Not activated']);
                    } else {
                        ajaxerror.text('Error while sending request.').show();
                        // google analytics, fire tracking event
                        _gaq.push(['_trackEvent', 'Forgot', 'Error']);
                    }
                    setTimeout(function() {
                        ajaxerror.fadeOut(200, function() {
                            ajaxerror.text('');
                        });
                    }, 2000);
                }
            });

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

	// Client side login mail validation + ajax request
	$('#login form').submit(function(e) {
		var $this = $(this),
			mailfield = $('#login .modal-body #email'),
			passfield = $('#login .modal-body #password'),
            servfield = $('#login #service'),
            retfield = $('#login #return_to'),
			loader = $('#login .modal-footer .ajax-loader'),
			ajaxerror = $('#login .modal-footer .ajax-error');
		e.preventDefault();
		e.stopPropagation();
		if (!$this.hasClass('disabled')) {
			$this.addClass('disabled');
			mailfield.attr('disabled', true);
			passfield.attr('disabled', true);
			loader.fadeIn(200);
			var mail = mailfield.val(),
				pass = passfield.val(),
                service = servfield.val(),
                return_to = retfield.val();
	        $.ajax({
	            type: "POST",
	            data: {'email': mail, 'password': pass, 'service': service, 'return_to': return_to },
                headers: { "cache-control": "no-cache" },
	            url: '/login',
	            success: function(data) {
	            	//loader.fadeOut(200);
	            	//$this.removeClass('disabled');
					//mailfield.attr('disabled', false);
					//passfield.attr('disabled', false);
	            	//$('#signup').modal("hide");
					//$('#success-signup').modal();
	                // google analytics, fire tracking event
	                sessionStorage.setItem('promo', null);
                    if (data['redirect']) {
                        window.location = data['redirect'];
                    } else {
                        window.location = "/";
                    }
	                // google analytics, fire tracking event
	                _gaq.push(['_trackEvent', 'Login', 'Success']);
	            },
	            error: function(jqXHR, textStatus, errorThrown) {
	            	loader.hide();
	            	$this.removeClass('disabled');
					mailfield.attr('disabled', false);
					passfield.attr('disabled', false);
	            	ajaxerror.text('Authentication failed.').show();
	            	setTimeout(function() {
	            		ajaxerror.fadeOut(200, function() {
	            			ajaxerror.text('');
	            		});
	            	}, 2000);
	                // google analytics, fire tracking event
	                _gaq.push(['_trackEvent', 'Login', 'Failure']);
	            }
	        });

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
