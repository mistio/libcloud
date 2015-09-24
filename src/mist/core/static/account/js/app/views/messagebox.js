define('app/views/messagebox', ['app/views/templated'],
    /**
     * Message Box Dialog
     *
     * @returns Class
     */
    function(TemplatedView) {
        return App.MessageBoxView = TemplatedView.extend({

            templateName: 'messagebox',

            closeMessage: function() {

                $('#message-box').popup('close');
                var controller = Mist.notificationController;
                if (controller.msgCallback) {
                    controller.msgCallback();
                }
                controller.set('msgHeader', '');
                controller.set('msgPart1', '');
                controller.set('msgPart2', '');
                controller.set('msgPart3', '');
                controller.set('msgPart4', '');
                controller.set('msgCallback', null);
            },
        });
    }
);
