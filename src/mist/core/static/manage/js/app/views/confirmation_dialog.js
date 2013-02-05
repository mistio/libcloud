define('app/views/confirmation_dialog', ['text!app/templates/confirmation_dialog.html', 'ember'],
    /**
     *
     * Confirmation Dialog
     *
     * @returns Class
     */
    function(confirmation_dialog_html) {

        return Ember.View.extend({

            //TODO add event handlers for each element on the dialog

            deleteButtonClick: function(){
                $('#user-delete-confirm').slideDown();
            },

            deleteCancelButtonClick: function(){
                $('#user-delete-confirm').slideUp();
            },

            deleteConfirmButtonClick: function(){
                var that = this;
                $.ajax({
                    url: '/users/' + this.user.id,
                    type: 'DELETE',
                    success: function(result) {
                        history.back();
                        $('#user-delete-confirm').hide();
                        var i = Mist.usersController.content.indexOf(that.user);
                        // refresh user buttons
                        Mist.usersController.arrayContentWillChange();
                        Mist.usersController.removeObject(that.user);
                        Mist.usersController.arrayContentDidChange();
                        Ember.run.next(function(){
                            $('#user-buttons').controlgroup('refresh');
                        });
                    }
                });
            },

            toggleUser: function(){
                Mist.user.set('enabled',!Mist.user.enabled);
                Ember.run.next(function(){
                    $('.user-toggle').slider('refresh');
                });
            },
            
            init: function() {
                this._super();
                // cannot have template in home.pt as pt complains
                this.set('template', Ember.Handlebars.compile(confirmation_dialog_html));
            },
        });
    }
);
