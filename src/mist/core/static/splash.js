$(document).ready(function() {


	var headerHeight = $('#header').outerHeight(true),
		focusOffset = headerHeight + $(window).height() / 4;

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
		var subv = Math.max(0, Math.min(12, $(document).scrollTop())) * 0.5;
		$('.header-item').add('#header-title').stop(true, false).animate({'padding-top': headerPad - subv, 'padding-bottom': headerPad - subv}, 200);
	});

	$('#signup-header-link').click(function() {
		$('#signup').modal();
	});

	$('#login-header-link').click(function() {
		$('#login').modal();
	});

	//$('#upper-right').initializeAni();
});

// Initialize animation
$.fn.initializeAni = function() {
	var $this = $(this),
		elems = 66;

	// Construct the table
	$this.append('<div id="animation"></div>');
	var base = $this.find('div');

	for (i=0; i<elems; i++) {
		base.append('<div class="ani-div"><span></span></div>');
	}

	// Apply random initial classes
	base.find('span').each(function() {
		var type = parseInt(Math.random()*28);
		$(this).hide().addClass('type-'+type).fadeIn(600);
	});

	// Set up the animation timers
	$this.find('div span').setCellTimeout();

	// Set up animation timers for rows
	$this.find('div').setShowHideTimeout();

	$this.find('div').slice(0, 42).each(function(i) {
				var $this = $(this);
				setTimeout(function() {$this.fadeIn(400);}, 30*i);
			});
}

$.fn.setCellTimeout = function() {
	$(this).each(function() {
		var $this = $(this);
		setTimeout(function() {
			$this.fadeOut(900, function() {
				setTimeout(function() {
					var type = parseInt(Math.random()*28);
					$this.removeClass().addClass('type-'+type).fadeIn(700);
					$this.setCellTimeout();
				}, 1000);
			});
		}, Math.random()*12000 + 2800);
	});
}

$.fn.setShowHideTimeout = function() {
	var $this = $(this);
	setTimeout(function() {
		var visible = $this.filter(':visible').length,
			invisible = $this.length - visible,
			showprob = invisible * 2 / (visible + invisible);

		if (Math.random() < showprob) {
			// Show a row
			var row = $this.filter(':not(:visible)').slice(0, Math.random()*8);
			row.each(function(i) {
				var $this = $(this);
				setTimeout(function() {$this.fadeIn(500);}, 100*i);
			});
			
		} else {
			// Hide a row
			var row = $this.filter(':visible').slice(visible-Math.random()*8, visible);
			var l = row.length;
			row.each(function(i) {
				var $this = $(this);
				setTimeout(function() {$this.fadeOut(500);}, 100*(l-i));
			});
		}
		$this.setShowHideTimeout();
	}, Math.random()*3000 + 1900);
}