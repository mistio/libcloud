define('app/controllers/confirmation', ['ember'],
    /**
     *  Confirmation Controller
     *
     * @returns Class
     */
    function() {
        return Ember.Object.extend({

            show: function() {
                $('#confirmation-popup').popup('open');
            },

            confirm: function() {
                $('#confirmation-popup').popup('close');
                this.callback();
                this.set('callback', function(){});
            },

            reject: function() {
                $('#confirmation-popup').popup('close');
            },

            setUp: function(title, text, callback) {
                this.set('title', title)
                    .set('text', text)
                    .set('callback', callback)
                    .show();
            }
        });
    }
);
