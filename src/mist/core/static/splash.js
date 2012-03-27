$(document).ready(function() {


	var headerHeight = $('#header').outerHeight(true),
		focusOffset = headerHeight + $(window).height() / 4;

		$('#upper-right').css('right', '-10px');
	$('#upper-right-back').css('right', '-100px');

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

	$('#signup-header-link').click(function() {
		$('#signup').modal();
	});

	$('#login-header-link').click(function() {
		$('#login').modal();
	});

	$('#privacy-policy-link').click(function() {
		$('#privacy-policy').modal();
        return false;
	});
});

$(window).load(function() {

	setTimeout(function() {
		$('#upper-right').animate({'right' : '65px'}, 500);
		$('#upper-right-back').animate({'right' : '-220px'}, 500);
	}, 700);
	toggleLEDs();
});

function toggleLEDs() {
	$('#upper-right-back').toggleClass('turnon');
	setTimeout(toggleLEDs, Math.random() * 100 + 12);
}
