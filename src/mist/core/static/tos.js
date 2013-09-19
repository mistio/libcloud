$(document).ready( function() {
    $('#privacy-link').click(function(e) {
        e.preventDefault();
        e.stopPropagation();
        $('#tos').dialog('close');
        setTimeout('window.parent.location.hash = "#privacy";', 300);
    });
});
