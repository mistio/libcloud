define('app/views/user_menu', ['app/views/templated'],
    /**
     *  User Menu View
     *
     *  @returns Class
     */
    function(TemplatedView) {
        return TemplatedView.extend({

            /**
             *  Properties
             */

            //TODO: change the logo_splash.png to user.png
            gravatarURL: EMAIL && ('https://www.gravatar.com/avatar/' + md5(EMAIL) + '?d=' +
                  encodeURIComponent('https://mist.io/resources/images/sprite-images/user.png') +'&s=' + (window.devicePixelRatio > 1.5 ? 72 : 36)),


            /**
             *
             *  Actions
             *
             */

            actions: {

                meClicked: function(){
                    $('#user-menu-popup').popup('open');
                },

                logoutClicked: function() {
                    window.location = '/logout';
                }
            }
        });
    }
);
