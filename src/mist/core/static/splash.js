$(document).ready(function() {
	var headerHeight = $('#header').outerHeight(true),
		focusOffset = headerHeight + $(window).height() / 5;

	$(window).scroll(function() {
		$('.header-item').add('#header-title').each(function(i) {
			var $this = $(this),
				section = $($(this).attr('href')),
				tp = $(document).scrollTop();

			if (section && tp >= section.offset().top - focusOffset) {
				$('.header-item').add('#header-title').removeClass('active')
				$this.addClass('active');
			}
		});
	});

	$('.header-item').add('#header-title').click(function(e) {
		var item = $($(this).attr('href'));
		if (item) {
			$('html, body').animate({
	            scrollTop: item.offset().top - headerHeight
	        },
	        300);
	        e.preventDefault();
	        return false;
		}
	});
});