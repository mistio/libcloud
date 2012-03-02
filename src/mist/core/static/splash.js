$(document).ready(function() {


	var headerHeight = $('#header').outerHeight(true),
		focusOffset = headerHeight + $(window).height() / 4;

	// Scrollspy-like behavior.
	$(window).scroll(function() {
		$('.header-item').add('#header-title').each(function(i) {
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
	$('.header-item').add('#header-title').filter(':not(#signup-header-link)').click(function(e) {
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
		var subv = Math.max(0, Math.min(12, $(document).scrollTop())) * 0.5;
		$('.header-item').add('#header-title').stop(true, false).animate({'padding-top': headerPad - subv, 'padding-bottom': headerPad - subv}, 200);
	});

	$('#signup-header-link').click(function() {
		$('#signup').modal();
	});

	$('#login-header-link').click(function() {
		$('#login').modal();
	});
});
