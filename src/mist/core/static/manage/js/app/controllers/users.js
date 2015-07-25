define('app/controllers/users', ['app/models/user', 'ember'],
    //
    //  Users Controller
    //
    //  @returns Class
    //
    function (User) {

        'use strict';

        return Ember.Controller.extend(Ember.Evented, {


            //
            //
            //  Properties
            //
            //


            model: [],
            loading: null,
            userRequest: null,


            //
            //
            //  Initialization
            //
            //


            load: function (callback) {
                warn('load users controller');
                var that = this;
                this.set('loading', true);
                Mist.ajax.GET('/users', {}).success(function (users) {
                    that._setModel(users);
                }).error(function () {
                    that._reload();
                    Mist.notificationController.notify('Failed to load users');
                }).complete(function (success, users) {
                    that.set('loading', false);
                    if (callback) callback(success, users);
                });
            }.on('init'),


            //
            //
            //  Methods
            //
            //


            deleteUser: function (userId, callback) {
                var that = this;
                this.set('deletingUser', true);
                Mist.ajax.DELETE('/users/' + userId, {}).success(function () {
                    that._deleteUser(userId);
                }).error(function (message) {
                    Mist.notificationController.notify('Failed to delete user', message);
                }).complete(function (success) {
                    that.set('deletingUser', false);
                    if (callback) callback(success, userId);
                });
            },


            changeUserRole: function (user, isAdmin, callback) {
                var that = this;
                this.set('changingUserRole', true);
                Mist.ajax.POST('/users/' + user.email, {
                    'grant_admin': isAdmin
                }).success(function () {
                    user.set('role', isAdmin ? 'Admin' : '');
                }).error(function (message) {
                    Mist.notificationController.notify('Failed to change ' + user.email +
                        ' admin role : ' + message);
                }).complete(function (success) {
                    that.set('changingUserRole', false);
                    if (callback) callback(success);
                });
            },


            changeUserStatus: function (user, status, callback) {
                var that = this;
                this.set('changingUserStatus', true);
                Mist.ajax.POST('/users/' + user.email, {
                    'change_status': status
                }).success(function () {
                    user.set('status', status);
                }).error(function (message) {
                    Mist.notificationController.notify('Failed to change ' + user.email +
                        ' status : ' + message);
                }).complete(function (success) {
                    that.set('changingUserStatus', false);
                    if (callback) callback(success);
                });
            },


            assignPromo: function (user, promo, callback) {
                var that = this;
                this.set('assigningPromo', true);
                Mist.ajax.POST('/users/' + user.email, {
                    'action': 'assign_promo_code',
                    'promo_code': promo
                }).success(function () {
                    user.set('status', status);
                }).error(function (message) {
                    Mist.notificationController.notify(
                        'Failed to assgign promo to ' + user.email +
                        ' : ' + message);
                }).complete(function (success) {
                    that.set('assigningPromo', false);
                    if (callback) callback(success);
                });
            },


            extendPlan: function (user, additionalDays, callback) {
                var that = this;
                this.set('extendingPlan', true);
                Mist.ajax.POST('/users/' + user.email, {
                    'action': 'extend_plan',
                    'days': additionalDays
                }).error(function (message) {
                    Mist.notificationController.notify(
                        'Failed to extend plan to ' + user.email +
                        ' : ' + message);
                }).complete(function (success) {
                    that.set('extendingPlan', false);
                    if (callback) callback(success);
                });
            },


            assignEnterprise: function (user, price, machinesLimit, callback) {
                var that = this;
                this.set('assigningEnterprise', true);
                Mist.ajax.POST('/users/' + user.email, {
                    'action': 'assign_enterprise_plan',
                    'price': parseInt(price),
                    'machines_limit': parseInt(machinesLimit)
                }).success(function () {
                    user.set('hasEnterprise', true);
                }).error(function (message) {
                    Mist.notificationController.notify(
                        'Failed to assign enterprise plan to ' + user.email +
                        ' : ' + message);
                }).complete(function (success) {
                    that.set('assigningEnterprise', false);
                    if (callback) callback(success);
                });
            },


            removeEnterprise: function (user, callback) {
                var that = this;
                this.set('removingEnterprise', true);
                Mist.ajax.POST('/users/' + user.email, {
                    'action': 'remove_enterprise_plan',
                }).success(function () {
                    user.set('hasEnterprise', false);
                }).error(function (message) {
                    Mist.notificationController.notify(
                        'Failed to remove enterprise plan to ' + user.email +
                        ' : ' + message);
                }).complete(function (success) {
                    that.set('removingEnterprise', false);
                    if (callback) callback(success);
                });
            },


            getRequestedUser: function () {
                return this.getUser(this.userRequest);
            },


            getUser: function (userId) {
                return this.model.findBy('id', userId);
            },


            //
            //
            //  Pseudo-Private Methods
            //
            //


            _reload: function () {
                Ember.run.later(this, function () {
                    this.load();
                }, 2000);
            },


            _setModel: function (users) {
                Ember.run(this, function () {
                    var newModel = [];
                    users.forEach(function (user) {
                        user.id = user.email;
                        newModel.push(User.create(user));
                    });
                    this.set('model', newModel);
                    this.trigger('onUserListChange');
                });
            },


            _deleteUser: function (userId) {
                Ember.run(this, function () {
                    this.model.removeObject(this.getUser(userId));
                    this.trigger('onUserListChange');
                    this.trigger('onUserDelete');
                });
            },


            _updateSelectedUsers: function () {
                Ember.run(this, function () {
                    var newSelectedUsers = [];
                    this.model.forEach(function (user) {
                        if (user.selected) newSelectedUsers.push(user);
                    });
                    this.set('selectedUsers', newSelectedUsers);
                    this.trigger('onSelectedUsersChange');
                });
            },


            //
            //
            //  Observers
            //
            //


            selectedUsersObserver: function () {
                Ember.run.once(this, '_updateSelectedUsers');
            }.observes('model.@each.selected')
        });
    }
);
