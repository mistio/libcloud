
$(document).ready(function() {

    if(window.location.hash) {
        var hash = window.location.hash.substring(1); //Puts hash in variable, and removes the # character
        if (hash == 'thankyou') {
            //$('#thankyou').modal();
            // google analytics, fire tracking event
            _gaq.push(['_trackEvent', 'Activation', 'Success']);
        } else if (hash == 'badkey') {
            //$('#badkey').modal();
            // google analytics, fire tracking event
            _gaq.push(['_trackEvent', 'Activation', 'Failure']);
        }
    }
    //window.location.hash = '';
    $('.modal-header a.ui-btn.ui-corner-top').off('click').on('click', function() {
        $.mobile.changePage('#main-page', 'none');
    });
    
	var headerHeight = $('#header').outerHeight(true),
		focusOffset = headerHeight + $(window).height() / 4;

	$('#upper-right').css('right', '-10px');
	$('#upper-right-back').css('right', '-100px');

    // focus on input in modal-body click
    $('.modal-body').click(function(){$(this).children('input').focus();})
    
    $('.modal-backdrop').click(function(){return False;});
	// Scrollspy-like behavior.
	$(window).scroll(function() {
		$('.header-item:not(.noscroll)').add('#header-title').each(function(i) {
			var $this = $(this),
				section = $($(this).attr('href')),
				tp = $(document).scrollTop();

			if (section.offset() && tp >= section.offset().top - focusOffset) {
				$('.header-item').add('#header-title').removeClass('active')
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
		$('.header-item').add('#header-title').stop(true, false).animate({'padding-top': headerPad - subv, 'padding-bottom': headerPad - subv}, 200);
	});

	$('#signup-header-link').bind('click' , function() {
        // google analytics, fire tracking event
        _gaq.push(['_trackEvent', 'Singup', 'Initialize', 'Main menu signup']);
	});

	$('#login-header-link').click(function(e) {
		// google analytics, fire tracking event
        _gaq.push(['_trackEvent', 'Login', 'Initialize', 'Header Login Clicked']);
	});

    $('#bottom-signup-button').bind('click' , function() {
        // google analytics, fire tracking event
        _gaq.push(['_trackEvent', 'Singup', 'Initialize', 'Bottom signup button']);
	});

    $('#top-signup-button').bind('click' , function() {
        // google analytics, fire tracking event
        _gaq.push(['_trackEvent', 'Singup', 'Initialize', 'Top signup button']);
	});

	$('#privacy-policy-link').click(function() {
		$('#privacy-policy').modal();
        // google analytics, fire tracking event
        _gaq.push(['_trackEvent', 'Privacy Policy', 'Read']);
        return false;
	});

	//
	// Signup modal behavior.
	//
	$(document).on('keyup change click', '#signup .modal-body input', function() {
		var mail = $(this).val();
		if (validateEmail(mail)) {
			$('#signup .modal-footer input').button('enable');
		} else {
			$('#signup .modal-footer input').button('disable');
		}
	});

	// Register client-side mail validation
	$('#signup .modal-footer input').click(function(e) {
		var $this = $(this),
			inputfield = $('#signup .modal-body input'),
			loader = $('#signup .modal-footer .ajax-loader'),
			ajaxerror = $('#signup .modal-footer .ajax-error');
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
	            url: '/register',
	            success: function(data) {
	            	loader.fadeOut(200);
	            	$this.removeClass('disabled');
					inputfield.attr('disabled', false);
					$('#signup').dialog('close');
					$.mobile.changePage('#success-signup','none');
	                // google analytics, fire tracking event
	                _gaq.push(['_trackEvent', 'Signup', 'Register', 'Success']);
	            },
	            error: function(jqXHR, textStatus, errorThrown) {
	            	loader.hide();
	            	$this.removeClass('disabled');
					inputfield.attr('disabled', false);
					if (jqXHR.status == 302){
					    ajaxerror.text('Already registered!').show();
	                    // google analytics, fire tracking event
	                    _gaq.push(['_trackEvent', 'Signup', 'Register', 'Already registered']);
					} else if (jqXHR.status == 400) {
					    ajaxerror.text('Invalid email address').show();
	                    // google analytics, fire tracking event
	                   _gaq.push(['_trackEvent', 'Signup', 'Register', 'Invalid email']);
					} else {
					    ajaxerror.text('Error while sending request.').show();
	                    // google analytics, fire tracking event
	                    _gaq.push(['_trackEvent', 'Signup', 'Register', 'Error']);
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
	$(document).on('keyup change blur', '#login .modal-body input', function() {
		var mail = $('#login .modal-body #email').val(),
			pass = $('#login .modal-body #password').val();
		if (validateEmail(mail) && pass && pass.length >= 0) {
			$('#login .modal-footer input').button('enable');
		} else {
			$('#login .modal-footer input').button('disable');
		}
	});

	// Client side login mail validation + ajax request
	$('#login .modal-footer input').click(function(e) {
		var $this = $(this),
			mailfield = $('#login .modal-body #email'),
			passfield = $('#login .modal-body #password'),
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
				pass = passfield.val();
	        $.ajax({
	            type: "POST",
	            data: 'email=' + mail + '&password=' + pass,
	            url: '/login',
	            success: function(data) {
	            	//loader.fadeOut(200);
	            	//$this.removeClass('disabled');
					//mailfield.attr('disabled', false);
					//passfield.attr('disabled', false);
	            	//$('#signup').modal("hide");
					//$('#success-signup').modal();
	                // google analytics, fire tracking event
	                window.location = "/";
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
		$('#upper-right-back').fadeIn(100).animate({'right' : '-220px'}, 500);
	}, 700);

    var social = '  <div class="social-element twitter">\
                      <a href="https://twitter.com/mist_io" class="twitter-follow-button"\
                      data-show-count="false" data-show-screen-name="false">Follow @mist_io</a>\
                      <script>\
                        !function(d,s,id){var js,fjs=d.getElementsByTagName(s)[0];if(!d.getElementById(id)){js=d.createElement(s);js.id=id;js.src="//platform.twitter.com/widgets.js";fjs.parentNode.insertBefore(js,fjs);}}(document,"script","twitter-wjs");\
                      </script>\
                    </div>\
                    <div class="social-element facebook">\
                        <iframe src="//www.facebook.com/plugins/like.php?href=https%3A%2F%2Fmist.io&amp;send=false&amp;locale=en_US&amp;layout=button_count&amp;width=60&amp;show_faces=false&amp;action=like&amp;colorscheme=light&amp;font&amp;height=21&amp;appId=244389465619852" scrolling="no" frameborder="0" style="border:none; overflow:hidden; width:60px; height:21px;" allowTransparency="true"></iframe>\
                    </div>\
                    <div class="social-element gplus">\
                        <g:plusone size="medium" annotation="none"></g:plusone>\
                        <script type="text/javascript">\
                          (function() {\
                            var po = document.createElement("script"); po.type = "text/javascript"; po.async = true;\
                            po.src = "https://apis.google.com/js/plusone.js";\
                            var s = document.getElementsByTagName("script")[0]; s.parentNode.insertBefore(po, s);\
                          })();\
                        </script>\
                    </div>\
                    <div class="social-element pinterest">\
                      <a href="https://pinterest.com/pin/create/button/?url=http%3A%2F%2Fmist.io&media=https%3A%2F%2Fmist.io%2Fcore%2Fbg_splash2.png&description=mist.io%3A%20Manage%20and%20monitor%20your%20virtual%20machines%20across%20multiple%20clouds%20with%20a%20mobile%20friendly%20web%20app." class="pin-it-button" count-layout="horizontal"><img border="0" src="//assets.pinterest.com/images/PinExt.png" title="Pin It" /></a>\
                      <script type="text/javascript" src="https://assets.pinterest.com/js/pinit.js"></script>\
                    </div>';
                        
    $('#footer-social').html(social);
    
	toggleLEDs();
});

function toggleLEDs() {
	$('#upper-right-back').toggleClass('turnon');
	setTimeout(toggleLEDs, Math.random() * 100 + 12);
}

$(document).on('pageshow', '#signup', function() {
	$('#signup .modal-footer input').button('disable');
    $('#signup input#email').val('');
    //add it in the DOM queue to ensure it runs after drawing the element
    setTimeout(function(){
        $('#signup input#email').focus();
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

// email validation
// http://www.zparacha.com/validate-email-address-using-javascript-regular-expression/
function validateEmail(elementValue){
   var emailPattern = /^[a-zA-Z0-9._-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,4}$/;
   return emailPattern.test(elementValue);
 }

// fixed elements scrolling fix for mobile devices
 //window.onscroll = function() {
 // document.getElementById('wrap-header').style.top =
//     (window.pageYOffset) + 'px';
//};

// http://kangax.github.com/cft/#IS_POSITION_FIXED_SUPPORTED
function IsFixedSupported() {
  var container = document.body;
  
  if (document.createElement && container && container.appendChild && container.removeChild) {
    var el = document.createElement('div');
    
    if (!el.getBoundingClientRect) return null;
        
    el.innerHTML = 'x';
    el.style.cssText = 'position:fixed;top:100px;';
    container.appendChild(el);

    var originalHeight = container.style.height,
        originalScrollTop = container.scrollTop;

    container.style.height = '3000px';
    container.scrollTop = 500;

    var elementTop = el.getBoundingClientRect().top;
    container.style.height = originalHeight;
    
    var isSupported = (elementTop === 100);
    container.removeChild(el);
    container.scrollTop = originalScrollTop;

    return isSupported;
  }
  return null;
}