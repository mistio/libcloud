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
		this.handlePricing();
		this.modalFormsToggle();
		this.register();
		this.signin();
		this.passwordSet();
		this.passwordReset();
		this.passwordRequestReset();
		this.animations();
		this.sideNav();
		this.scrollTop();
		this.scrollTo();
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
		Mist.returnTo      = (window.RETURN_TO === undefined) ? null : window.RETURN_TO;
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

		if (Mist.login) {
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

		$('.terms a').leanModal({
			opacity: 0
		});
	},
	register            : function () {

		/* Signup with Google */
		$('.signup-google').click(function () {
			var url = "./social_auth/login/google-oauth2";
			$(location).attr('href', url);
		});

		/* Signup with GitHub */
		$('.signup-github').click(function () {
			var url = "./social_auth/login/github";
			$(location).attr('href', url);
		});

		$('#registerForm').validate({
			errorElement  : "p",
			errorClass    : "help-block invalid",
			rules         : {
				name : {
					required: true
				},
				email: {
					required: true,
					email   : true
				}
			},
			messages      : {
				name : {
					required: '<i class="mdi-navigation-close"></i>&nbsp;Please enter your firstname'
				},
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
				    name          = myform.find('input[name="name"]').val(),
				    email         = myform.find('input[name="email"]').val(),
				    inputs        = myform.find('input'),
				    submit        = myform.find('button'),
				    token         = Mist.promoUrlToken,
				    selected_plan = sessionStorage.getItem('selectedPlan');

				myform.find('.help-block').remove();

				$.ajax({
					url       : '/register',
					type      : 'POST',
					dataType  : 'json',
					cache     : false,
					data      : {
						name         : name,
						email        : email,
						token        : token,
						selected_plan: selected_plan
					},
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
		$('.signin-google').click(function () {
			var url = "./social_auth/login/google-oauth2";
			$(location).attr('href', url);
		});

		/* Signup with GitHub */
		$('.signin-github').click(function () {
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
				    email    = myform.find('input[name="email"]').val(),
				    password = myform.find('input[name="password"]').val(),
				    inputs   = myform.find('input'),
				    submit   = myform.find('button'),
				    service  = Mist.service,
				    returnTo = Mist.returnTo;

				myform.find('.help-block').remove();
				console.log(email, password);
				$.ajax({
					url       : '/login',
					type      : 'POST',
					dataType  : 'json',
					headers   : {'Csrf-Token': CSRF_TOKEN},
					cache     : false,
					data      : {
						email    : email,
						password : password,
						service  : service,
						return_to: returnTo
					},
					success   : function (data) {
						sessionStorage.setItem('promo', null);

						// Redirect user
						if (redirectTo) {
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
				    password = myform.find('input[name="password"]').val(),
				    key      = Mist.key,
				    inputs   = myform.find('input'),
				    submit   = myform.find('button');

				myform.find('.help-block').remove();

				$.ajax({
					url       : '/set_password',
					type      : 'POST',
					dataType  : 'json',
					cache     : false,
					data      : {
						password: password,
						key : key
					},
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
						myform.prepend('<p class="text-center text-blue spinner"><i class="fa fa-refresh fa-spin fa-2x"></i></p>');
						inputs.prop("disabled", true);
						submit.button('loading');
					},
					complete  : function () {
						myform.find('.spinner').remove();
						inputs.prop("disabled", false);
						submit.button('reset');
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
				    password = myform.find('input[name="password"]').val(),
				    key      = Mist.key,
				    inputs   = myform.find('input'),
				    submit   = myform.find('button');

				myform.find('.help-block').remove();

				$.ajax({
					url       : '/reset_password',
					type      : 'POST',
					dataType  : 'json',
					cache     : false,
					data      : {
						password: password,
						key     : key
					},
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
				    email  = myform.find('input[name="email"]').val(),
				    inputs = myform.find('input'),
				    submit = myform.find('button');

				myform.find('.help-block').remove();

				$.ajax({
					url       : '/forgot',
					type      : 'POST',
					dataType  : 'json',
					cache     : false,
					data      : {
						email: email
					},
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
	scrollTop : function () {
		$(window).scroll(function () {
			var el = $('#top');
			$(window).scrollTop() > 300 ? $(el).fadeIn('slow') : $(el).fadeOut('slow');
		});

		$('#top').on('click', function (e) {
			e.preventDefault();
			$('html, body').animate({
				scrollTop: 0
			}, 400);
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
	}
};



