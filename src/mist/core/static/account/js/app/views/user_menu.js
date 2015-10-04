define('app/views/user_menu', ['ember', 'md5'],
    /**
     *  User Menu Component
     *
     *  @returns Class
     */
    function () {

        'use strict';

        return App.UserMenuComponent = Ember.Component.extend({

            // 
            // Properties
            // 
             
            templateName: 'user_menu',
            isNotCore: !IS_CORE,
            accountUrl: '/account',
            gravatarURL: EMAIL && ('https://www.gravatar.com/avatar/' + md5(EMAIL) + '?d=' +
                  encodeURIComponent('https://mist.io/resources/images/sprite-images/user.png') +'&s='+(window.devicePixelRatio > 1.5 ? 100 : 50)),
            hasName: Ember.computed('Mist.detailsController.detailsFirstName', 'Mist.detailsController.detailsLastName', function() {
                return Mist.detailsController.detailsFirstName && Mist.detailsController.detailsLastName;
            }),
            gravatarName: Ember.computed('hasName', function() {
                return this.get('hasName') ? Mist.detailsController.detailsFirstName + ' ' + Mist.detailsController.detailsLastName : EMAIL;
            }),


            // 
            // Actions
            //


            actions: {

                meClicked: function(){
                    $('#user-menu-popup').popup('open');
                },

                loginClicked: function() {
                    $('#user-menu-popup').popup('close');
                    Ember.run.later(function() {
                        Mist.loginController.open();
                    }, 300);
                },

                logoutClicked: function() {
                    window.location = '/logout';
                }
            }
        });
    }
);
