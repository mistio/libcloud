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
	            scrollTop: item.offset() ? item.offset().top - headerHeight : -1
	        },
	        300);
	        e.preventDefault();
	        return false;
		}
	});

	$('#signup-header-link').click(function() {
		$('#signup').modal();
	});
});