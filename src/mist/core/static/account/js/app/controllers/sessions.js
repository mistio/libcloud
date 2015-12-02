define('app/controllers/sessions', ['ember'],
    /**
     *  Plans Controller
     *
     *  @returns Class
     */
    function() {
        return Ember.Object.extend({

            model: [],

            load: function() {

                var that = this;

                // Creating the plans into an ember.run.next loop
                // because the models' init function needs to access
                // the plansController
                Ember.run.next(function() {
                    Mist.sessions.forEach(function(session, index) {
                        session.weightIndex = index;
                        // fix firefox date handling
                        session.created_at = new Date(session.created_at).getTimeFromNow()
                        session.last_accessed_at = new Date(session.last_accessed_at).getTimeFromNow()
                        that.model.pushObject(session);
                    });
                });

            }.on('init'),

            reload: function() {
                this.set('model', []);
                this.load();
            },

            removeSession: function(id) {
                Mist.sessions = Mist.sessions.rejectBy("id",id)
                this.reload()
            }
        });
    }
);



// Date.prototype.getTimeFromNow = function () {
//     var now = new Date();
//     var diff = now - this;
//     var ret = '';
//
//     if (diff < 10 * TIME_MAP.SECOND)
//         ret = 'Now';
//
//     else if (diff < TIME_MAP.MINUTE)
//         ret = parseInt(diff / TIME_MAP.SECOND) + ' sec';
//
//     else if (diff < TIME_MAP.HOUR)
//         ret = parseInt(diff / TIME_MAP.MINUTE) + ' min';
//
//     else if (diff < TIME_MAP.DAY)
//         ret = parseInt(diff / TIME_MAP.HOUR) + ' hour';
//
//     else if (diff < 2 * TIME_MAP.DAY)
//         ret = 'Yesterday';
//
//     else if (diff < TIME_MAP.YEAR)
//         ret = this.getMonthName(true) +  ' ' + this.getDate();
//
//     if (ret.indexOf('sec') > -1 ||
//         ret.indexOf('min') > -1 ||
//         ret.indexOf('hour') > -1) {
//
//         // Add 's' for plural
//         if (ret.split(' ')[0] != '1')
//             ret = ret + 's';
//
//         ret = ret + ' ago';
//     }
//
//     return ret;
// }
