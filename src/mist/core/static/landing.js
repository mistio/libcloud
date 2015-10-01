$(function() {
	Mist.init();
});

var Mist = {
	init: function() {
		this.animations();
		this.sideNav();
		this.scrollTop();
		this.scrollTo();
		this.modalFormToggle();
		this.signup();
		this.signin();
		this.passwordSet();
	},
	passwordSet: function() {
		$.validator.addMethod("regex", function (value, element, params) {
			var regex = /^(?=.*\d)(?=.*[a-z])(?=.*[A-Z])\w{6,}$/;

			return regex.test(value);
		}, $.validator.format('<i class="mdi-navigation-close"></i>&nbsp;Your password should have at least one number'));

		$('#passwordSetForm').validate({
			errorElement : "p",
			errorClass   : "help-block invalid",           
			rules: {
				password: {
					required: true,
					regex: true
				},
				confirm_password: {
					required: true,
					equalTo: "#password"
				}
			},
			messages : {
				password: {
					required : '<i class="mdi-navigation-close"></i>&nbsp;Please enter your password'
				},
				confirm_password: {
					required : '<i class="mdi-navigation-close"></i>&nbsp;Please enter your password again',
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
			submitHandler: function(form){
				var myform = $(form),
				email      = myform.find('input[name="email"]'),
				password   = myform.find('input[name="password"]'),
				inputs     = myform.find('input'),
				submit     = myform.find('button');

				myform.find('.help-block').remove();

				$.ajax({
					url      : '/login',
					type     : 'POST',
					dataType : 'json',
					cache    : false,
					data     : {
						email: email,
						password: password
					},
					success: function(data){
						if(data.error)
						{
							inputs.closest('.form-group').removeClass('has-success');
							Materialize.toast('Please enter valid data!', 4000);
						}
						else
						{

						}
					},
					error: function(){
						Materialize.toast('Our server has some issues!', 4000);
					},
					beforeSend : function() {
						myform.prepend('<p class="text-center text-blue spinner"><i class="fa fa-refresh fa-spin fa-2x"></i></p>');				
						inputs.prop("disabled", true);
						submit.button('loading');
					},
					complete: function() {
						myform.find('.spinner').remove();	
						inputs.prop("disabled", false);
						submit.button('reset');
					}
				});
			}      
		});
},
signup: function() {

	/* Signup with Google */
	$('.signup-google').click(function() {
		var url = "./social_auth/login/google-oauth2";
		$(location).attr('href', url);
	});

	/* Signup with GitHub */
	$('.signup-github').click(function() {
		var url = "./social_auth/login/github";
		$(location).attr('href', url);
	});

	$('#registerForm').validate({
		errorElement : "p",
		errorClass   : "help-block invalid",           
		rules: {
			name: {
				required: true
			},
			email: {
				required: true,
				email: true
			}
		},
		messages : {
			name: {
				required: '<i class="mdi-navigation-close"></i>&nbsp;Please enter your firstname'
			},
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
			if(errors > 0)
			{
				Materialize.toast('Please enter valid data!', 4000);
				$('#registerForm').find('.help-block').remove();
			}
		},
		submitHandler: function(form){
			var myform = $(form),
			name       = myform.find('input[name="name"]'),
			email      = myform.find('input[name="email"]'),
			inputs     = myform.find('input'),
			submit     = myform.find('button');

			myform.find('.help-block').remove();

			$.ajax({
				url      : '/register',
				type     : 'POST',
				dataType : 'json',
				cache    : false,
				data     : {
					name: name,
					email: email
				},
				success: function(data){
					if(data.error)
					{
						Materialize.toast('Please enter valid data!', 4000);
					}
					else
					{

					}
				},
				error: function(){
					Materialize.toast('Our server has some issues!', 4000);
				},
				beforeSend : function() {
					myform.prepend('<p class="text-center text-blue spinner"><i class="fa fa-refresh fa-spin fa-2x"></i></p>');				
					inputs.prop("disabled", true);
					submit.button('loading');
				},
				complete: function() {
					myform.find('.spinner').remove();	
					inputs.prop("disabled", false);
					submit.button('reset');
				}
			});
		}      
	});
},
signin: function() {

	/* Signup with Google */
	$('.signin-google').click(function() {
		var url = "./social_auth/login/google-oauth2";
		$(location).attr('href', url);
	});

	/* Signup with GitHub */
	$('.signin-github').click(function() {
		var url = "./social_auth/login/github";
		$(location).attr('href', url);
	});

	$('#loginForm').validate({
		errorElement : "p",
		errorClass   : "help-block invalid",           
		rules: {
			email: {
				email: true,
				required: true
			},
			password: {
				required: true
			}
		},
		messages : {           
			email: {
				email : '<i class="mdi-navigation-close"></i>&nbsp;Please enter a valid email',
				required : '<i class="mdi-navigation-close"></i>&nbsp;Please enter your email'
			},
			password: {
				required : '<i class="mdi-navigation-close"></i>&nbsp;Please enter your password'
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
		submitHandler: function(form){
			var myform = $(form),
			email      = myform.find('input[name="email"]'),
			password   = myform.find('input[name="password"]'),
			inputs     = myform.find('input'),
			submit     = myform.find('button');

			myform.find('.help-block').remove();

			$.ajax({
				url      : '/login',
				type     : 'POST',
				dataType : 'json',
				cache    : false,
				data     : {
					email: email,
					password: password
				},
				success: function(data){
					if(data.error)
					{
						inputs.closest('.form-group').removeClass('has-success');
						Materialize.toast('Please enter valid data!', 4000);
					}
					else
					{

					}
				},
				error: function(){
					Materialize.toast('Our server has some issues!', 4000);
				},
				beforeSend : function() {
					myform.prepend('<p class="text-center text-blue spinner"><i class="fa fa-refresh fa-spin fa-2x"></i></p>');				
					inputs.prop("disabled", true);
					submit.button('loading');
				},
				complete: function() {
					myform.find('.spinner').remove();	
					inputs.prop("disabled", false);
					submit.button('reset');
				}
			});
		}      
	});
},
modalFormToggle: function () {
	$('.email-btn').on('click', function(e){
		e.preventDefault();

		$(this)
		.hide(0)
		.closest('.modal-content').find('.social-buttons').hide(0).end()
		.closest('.modal-content').find('form').show(0).end()
		.closest('.modal-content').find('.social-statement').show(0);
	});

	$('.modal-trigger').leanModal({
		complete: function() {
			$('.modal-content')
			.find('form, .social-statement').hide(0).end()
			.find('.email-btn, .social-buttons').show(0).end()
			.find('input').val('').end()
			.find('.input-field').removeClass('has-error has-success').end()
			.find('label').removeClass('active').end()
			.find('.help-block').remove();
		}
	});
},
animations: function() {        
	var wow = new WOW({
		mobile: false
	});

	wow.init();
},
scrollTop: function() {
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
scrollTo: function() {
	$('.scroller').on('click', function (e) {
		e.preventDefault();

		var $link = $(this).attr('href'),
		$top = $($link).offset().top - $('.navbar-fixed').outerHeight();

		$('html, body').animate({
			scrollTop: $top
		}, 400);
	});
},
sideNav: function () {
	$('.button-collapse').sideNav({
		closeOnClick: true,
		edge: 'right'
	});
}
};



