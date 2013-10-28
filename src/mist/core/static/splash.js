// Immediately hide the racks image
document.getElementById('upper-right-back').style.display = 'none';

$(document).bind('pageinit', function(){
    if (window.location.hash == '#thankyou' || window.location.hash == '#badkey'
        || window.location.hash == 'pwreset') {
        $.mobile.changePage(window.location.hash);
    }
});

$(document).ready(function() {
    
    $('#login .modal-header a.ui-btn').click(function(){
        window.location='/'; 
    });

    // i think the following doesn't make any difference
    //~ $('.modal-header a.ui-btn.ui-corner-top').off('click').on('click', function() {
        //~ $.mobile.changePage('#main-page', 'none');
    //~ });

	var headerHeight = $('#header').outerHeight(true),
		focusOffset = headerHeight + $(window).height() / 4;

	$('#upper-right').css('right', '-10px');
	$('#upper-right-back').css('right', '-100px');

    // focus on input in modal-body click
    // we actually don't need this as it will trigger bug #464.
    //$('.modal-body').click(function(){$(this).children('input').focus();})

    $('.modal-backdrop').click(function(){return False;});
	// Scrollspy-like behavior.
	$(window).scroll(function() {
		$('.header-item:not(.noscroll)').add('#header-title').each(function(i) {
			var $this = $(this),
				section = $($(this).attr('href')),
				tp = $(document).scrollTop();

			if (section.offset() && tp >= section.offset().top - focusOffset) {
				$('.header-item').add('#header-title').removeClass('active');
				$this.addClass('active');
			}
		});
	});

	// Scrollto behavior.
	$('.header-item:not(.noscroll)').add('#header-title').click(function(e) {
		var item = $($(this).attr('href'));
		if (item) {
			$('html, body').animate({
	            scrollTop: item.offset() ? item.offset().top - headerHeight + 12: -1
	        },
	        300);
	        e.preventDefault();
	        return false;
		}
	});

	// Scale header a bit
	var headerPad = parseInt($('.header-item').css('padding-top'), 10);

	$(window).scroll(function() {
		var subv = Math.max(0, Math.min(10, $(document).scrollTop())) * 0.5;
		$('.header-item').add('#header-title').css({'padding-top': headerPad - subv, 'padding-bottom': headerPad - subv});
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
	$(document).on('keyup change click', '#signup .modal-body input', function() {
        var mail = $('#signup .modal-body #email').val();
        var firstname = $('#signup .modal-body #details-user-first-name').val();
        var lastname = $('#signup .modal-body #details-user-last-name').val();
        var companyname = $('#signup .modal-body #details-company-name').val();
        var numberofservers = $('#signup .modal-body #details-number_of_servers').val();
		if (validateEmail(mail) && firstname && lastname && companyname && numberofservers) {
			$('#signup .modal-footer input').button('enable');
		} else {
			$('#signup .modal-footer input').button('disable');
		}
	});

	$(document).on('change', '#signup .modal-body select', function() {
        var mail = $('#signup .modal-body #email').val();
        var firstname = $('#signup .modal-body #details-user-first-name').val();
        var lastname = $('#signup .modal-body #details-user-last-name').val();
        var companyname = $('#signup .modal-body #details-company-name').val();
        var numberofservers = $('#signup .modal-body #details-number_of_servers').val();
		if (validateEmail(mail) && firstname && lastname && companyname && numberofservers) {
			$('#signup .modal-footer input').button('enable');
		} else {
			$('#signup .modal-footer input').button('disable');
		}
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

    $('#link-to-tos').click(function(e) {
        e.preventDefault();
        e.stopPropagation();
        $('#signup').dialog('close');
        setTimeout('window.location = "/#tos";', 300);
    });

    $('#tos-signup-button').click(function(e) {
        e.preventDefault();
        e.stopPropagation();
        $('#tos').dialog('close');
        setTimeout('window.location = "/#signup";', 300);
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
                    type: "POST",
                    data: 'password=' + pass1+'&password_confirm='+pass2+'&key='+pwset_key,
                    url: '/set_password',
                    headers: { "cache-control": "no-cache" },
                    success: function(data) {
                        loader.fadeOut(200);
                        $this.removeClass('disabled');
                        inputfield.attr('disabled', false);
                        ajaxerror.text('Success!').show();
	                window.location = "/";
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

    //Play screencast
    $("#screencast-link").click(function(e) {
        $("#upper-right-back").remove(); //removing this one beause the css overrides .hide()
        $("#upper-right").hide();
        $("#upper-right-video").show();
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
            $("#signup-source-div").hide();
        }
         else {
            iframeWidth = 320;
            iframeHeight = 180;
        }

        var videoDiv = '<div id="upper-right-video"><iframe width="' + iframeWidth + '" ' +
                       'height="' + iframeHeight + '" ' +
                       'src="https://www.youtube-nocookie.com/embed/NZbpz1_sNQ8?rel=0&autoplay=1&vq=large" frameborder="0" allowfullscreen></iframe></div>';

        $("#upper").append(videoDiv);
    });

	// Register client-side mail validation
	$('#signup .modal-footer input').click(function(e) {
		var $this = $(this),
            mailfield = $('#signup .modal-body #email'),
            promocodefield = $('#signup .modal-body #promo_code'),
			loader = $('#signup .modal-footer .ajax-loader'),
			ajaxerror = $('#signup .modal-footer .ajax-error');
		e.preventDefault();
		e.stopPropagation();
        var firstname = $('#details-user-first-name').val();
        var lastname = $('#details-user-last-name').val();
        var companyname = $('#details-company-name').val();
        var numberofservers = $('#details-number_of_servers').val();
	    if (!$this.hasClass('disabled')) {
		    $this.addClass('disabled');
		    mailfield.attr('disabled', true);
		    promocodefield.attr('disabled', true);
		    loader.fadeIn(200);
		    var mail = mailfield.val(),
            promocode = promocodefield.val();
            $.ajax({
                type: "POST",
                data: {'email': mail, 
                       'firstname': firstname,
                       'lastname': lastname,
                       'companyname': companyname,
                       'numberofservers': numberofservers,
                       'promo_code': promocode
                },
                url: '/register',
                headers: { "cache-control": "no-cache" },
                    success: function(data) {
                        loader.fadeOut(200);
                        $this.removeClass('disabled');                                 
                        mailfield.attr('disabled', false);
                        promocodefield.attr('disabled', false);
                        $('#signup').dialog('close');
                        setTimeout("$.mobile.changePage('#success-signup','none');",300);
                        // google analytics, fire tracking event
                        _gaq.push(['_trackEvent', 'Register', 'Success']);
                    },
                    error: function(jqXHR, textStatus, errorThrown) {
                        loader.hide();
                        $this.removeClass('disabled');
                        mailfield.attr('disabled', false);
                        promocodefield.attr('disabled', false);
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

$(window).load(function() {

	setTimeout(function() {
        $('#upper-right').animate({'right' : '65px'}, 500);
        $('#upper-right-back').fadeIn(100).animate({'right' : '-220px'}, 500, function() {
            //$('#upper-right .screencast').animate({opacity:'1'}, 1000);
            }
        );
        $('#upper-right .screencast-container').fadeIn(2000)
	}, 700);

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
                    <div class="social-element angelist">\
                        <a data-mode="view" href="https://angel.co/mist-io?follow=1&type=Startup&id=162647"></a>\
                        <script src="https://angel.co/javascripts/embed.js" type="text/javascript"></script>\
                    </div>\
                    ';

    $('#footer-social').html(social);
    try{
    	if (!$.browser.msie) {
    		toggleLEDs();
    	}
	} catch(e){}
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
}

$(document).on('keyup keydown keypress', '.modal', closeOnEscape);
$(document).on('keyup keydown keypress', '.modal input', closeOnEscape);

$(document).on('pageshow', '#signup', function() {
	$('#signup .modal-footer input').button('disable');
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
