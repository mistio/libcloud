define('app/controllers/users', ['app/models/user', 'ember'],
    /**
     *  Users Controller
     *
     *  @returns Class
     */
    function(User) {
        return Ember.ArrayController.extend(Ember.Evented, {

            /**
             *  Properties
             */

            content: [],
            loading: null,
            userRequest: null,

            /**
             *
             *  Initialization
             *
             */

            load: function(callback) {

                var that = this;
                this.set('loading', true);
                Mist.ajax.GET('/users', {
                }).success(function(users) {
                    that._setContent(users);
                }).error(function() {
                    that._reload();
                    Mist.notificationController.notify('Failed to load users');
                }).complete(function(success, users) {
                    that.set('loading', false);
                    if (callback) callback(success, users);
                });
            }.on('init'),


            getRequestedUser: function() {
                if (this.userRequest) {
                    return this.getUser(this.userRequest);
                }
            },


            getUser: function(userId) {
                return this.content.findBy('id', userId);
            },


            /**
             *
             *  Pseudo-Private Methods
             *
             */

            _reload: function() {
                Ember.run.later(this, function() {
                    this.load();
                }, 2000);
            },


            _setContent: function(users) {
                Ember.run(this, function() {
                    var newContent = [];
                    users.forEach(function(user) {
                        user.id = user.email;
                        newContent.push(User.create(user));
                    });
                    this.set('content', newContent);
                    this.trigger('onUserListChange');
                });
            }
        });
    }
);
