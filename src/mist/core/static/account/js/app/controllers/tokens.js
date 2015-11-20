define('app/controllers/tokens', ['app/models/token', 'ember'],
    /**
     *  Plans Controller
     *
     *  @returns Class
     */
    function(Token) {
        return Ember.Object.extend({

            model: [],
            newToken:Ember.Object.create({name:null,value:null}),

            load: function() {

                var that = this;

                // Creating the plans into an ember.run.next loop
                // because the models' init function needs to access
                // the plansController
                Ember.run.next(function() {
                    Mist.tokens.forEach(function(token, index) {
                        token.weightIndex = index;
                        that.model.pushObject(token);
                    });
                });

            }.on('init'),

            reload: function() {
                this.set('model', []);
                this.load();
            },

            removeToken: function(id) {
                Mist.tokens = Mist.tokens.rejectBy("id",id)
                this.reload()
            }
        });
    }
);
