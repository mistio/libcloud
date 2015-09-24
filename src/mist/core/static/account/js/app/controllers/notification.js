define('app/controllers/notification', ['ember'],
    /**
     * Notification controller
     *
     * @returns Class
     */
    function() {
        return Ember.Object.extend({

            timeout: false,
            msgHeader: '',
            msgPart1: '',
            msgPart2: '',
            msgPart3: '',

            notify: function (message) {
                $('#notification-popup h1').text(message);
                $('#notification-popup').show();
                Ember.run.later(function () {
                    $('#notification-popup').hide();
                }, this.timeout ? this.timeout : 5000);
            },
            
            showMessagebox: function() {
                $('#message-box').popup('open').popup('reposition', {positionTo: 'window'});
                Ember.run.next(function() {
                    $('#message-box').popup('reposition', {positionTo: 'window'});
                    Ember.run.later(function() {
                        $('#message-box').popup('reposition', {positionTo: 'window'});
                    }, 300);
                });
            }
        });
    }
);
