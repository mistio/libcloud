define('app/views/log_list_item', ['app/views/templated'],
    //
    //  Promo List Item View
    //
    //  @returns Class
    //
    function (TemplatedView) {

        'use strict';

        return TemplatedView.extend({


            //
            //
            //  Properties
            //
            //

            tagName: 'li',


            //
            //
            //  Actions
            //
            //

            actions: {
                linkClicked: function () {
                    Mist.Router.router.transitionTo('log', this.log);
                }
            }
        });
    }
);
