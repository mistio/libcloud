define('app/views/home', ['app/views/page'],
    //
    //  Home View
    //
    //  @returns Class
    //
    function (PageView) {

        'use strict';

        return App.HomeView = PageView.extend({

            templateName: 'home',

            //
            //  Initialization
            //
            load: function () {
                warn('load home view');
            },

            actions: {

                sessionClicked: function (session) {
                    var user = Mist.usersController.getUser(session.email);
                    if (!user)
                        Mist.notificationController.timeNotify('User not found', 2000);
                    Mist.__container__.lookup('router:main').transitionTo('user', user);
                },

                incidentClicked: function (incident) {
                    var user = Mist.usersController.getUser(incident.email);
                    if (!user)
                        Mist.notificationController.timeNotify('User not found', 2000);
                    Mist.__container__.lookup('router:main').transitionTo('user', user);
                },

                shellClicked: function (shell) {
                    var user = Mist.usersController.getUser(shell.email);
                    if (!user)
                        Mist.notificationController.timeNotify('User not found', 2000);
                    Mist.__container__.lookup('router:main').transitionTo('user', user);
                }
            }
        });
    }
);
