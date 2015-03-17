define('app/views/home', ['app/views/templated'],
    //
    //  Home View
    //
    //  @returns Class
    //
    function (TemplatedView) {

        'use strict';

        return TemplatedView.extend({


            actions: {

                sessionClicked: function (session) {
                    var user = Mist.usersController.getUser(session.email);
                    if (!user)
                        Mist.notificationController.timeNotify('User not found', 2000);
                    Mist.Router.router.transitionTo('user', user);
                },

                incidentClicked: function (incident) {
                    var user = Mist.usersController.getUser(incident.email);
                    if (!user)
                        Mist.notificationController.timeNotify('User not found', 2000);
                    Mist.Router.router.transitionTo('user', user);
                },

                shellClicked: function (shell) {
                    var user = Mist.usersController.getUser(shell.email);
                    if (!user)
                        Mist.notificationController.timeNotify('User not found', 2000);
                    Mist.Router.router.transitionTo('user', user);
                }
            }
        });
    }
);
