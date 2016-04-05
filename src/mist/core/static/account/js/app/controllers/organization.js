define('app/controllers/organization', ['ember'],
    //
    //  Organization Controller
    //
    //  @returns Class
    //
    function() {

        'use strict';

        return Ember.Object.extend({

            newOrganization: Ember.Object.create({
                name: ''
            }),
            formReady: false,


            open: function() {
                this.clear();
            },

            addOrganization: function(args) {
                var that = this;
                that.set('addingOrganization', true);
                Mist.ajax
                    .POST('/org', {
                        'name': that.newOrganization.name
                    })
                    .success(function(organization) {
                        that._addOrganization(organization);
                    })
                    .error(function(message) {
                        Mist.notificationController.notify(message);
                    })
                    .complete(function(success) {
                        that.set('addingOrganization', false);
                    });
            },

            close: function() {
                this.clear();
                $('#organization-add-popup').popup('close');
            },

            clear: function() {
                this.get('newOrganization').setProperties({
                    name: ''
                });
                this.set('formReady', false);
            },

            _addOrganization: function(organization) {
                Mist.orgs.pushObject({
                    id: organization.id,
                    name: organization.name
                });
                $('#organization-add-popup').popup('close');

                Ember.run.later(function() {
                    Mist.dialogController.open({
                        type: DIALOG_TYPES.OK_CANCEL,
                        head: 'New Organization',
                        body: [{
                            paragraph: 'Organization "' + organization.name + '" was created successfully. Do you want to switch context?'
                        }],
                        callback: function(didConfirm) {
                            if (didConfirm) {
                                window.location.href = '/switch_context/' + organization.id;
                            }
                        }
                    });
                }, 100);
            },

            _updateFormReady: function() {
                this.set('formReady', !!this.get('newOrganization.name'));
            },

            //
            // Observers
            //

            formObserver: function() {
                Ember.run.once(this, '_updateFormReady');
            }.observes('newOrganization.name'),
        });
    }
);
