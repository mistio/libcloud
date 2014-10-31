define('app/controllers/logs', ['app/models/log', 'ember'],
    //
    //  Users Controller
    //
    //  @returns Class
    //
    function (Log) {

        'use strict';

        return Ember.ArrayController.extend(Ember.Evented, {


            //
            //
            //  Properties
            //
            //


            content: [],
            loading: null,
            userRequest: null,


            //
            //
            //  Initialization
            //
            //


            load: function (callback) {

                var that = this;
                this.set('loading', true);
                Mist.ajax.GET('/logs', {}).success(function (logs) {
                    that._setContent(logs);
                }).error(function () {
                    that._reload();
                    Mist.notificationController.notify('Failed to load logs');
                }).complete(function (success, logs) {
                    that.set('loading', false);
                    if (callback) callback(success, logs);
                });
            }.on('init'),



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


            _setContent: function (logs) {
                Ember.run(this, function () {
                    var newContent = [];
                    logs.forEach(function (log) {
                        newContent.push(Log.create(log));
                    });
                    this.set('content', newContent);
                    this.trigger('onUserListChange');
                });
            }
        });
    }
);