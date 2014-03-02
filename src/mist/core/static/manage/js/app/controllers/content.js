define( 'app/controllers/content', [ 'ember' ],
//
//  Content Controller
//
//  Wrapper controller which handles all common
//  functionalities of an ArrayController
//
function () {
    return Ember.ArrayController.extend( Ember.Evented, {


        //
        //  Properties
        //

        name: null,
        model: null,
        content: null,
        reloadInterval: null,


        //
        //  Initialization
        //


        init: function () {

        },


        //
        //  Server Dependent Methods
        //


        load: function ( callback ) {

            this.set( 'loading', true );

            var that = this;

            Mist.ajax.GET( '/' + this.name, {
            }).success( function ( newContent ) {
                that.setContent( newContent )
            }).error( function ( message ) {
                that.reload();
            }).complete( function ( success, data ) {

                that.set( 'loading', false );

                if ( callback instanceof Function )
                    callback( success, data );
            });
        },


        deleteItem$: function ( itemId, callback ) {

            this.set( 'deletingItem', this.deletingItem + 1 );

            var that = this;

            Mist.ajax.DELETE( '/' + this.name, {
            }).success( function () {
                that.deleteItem( itemId );
            }).complete( function ( success, data ) {

                that.set( 'deletingItem', this.deletingItem - 1 );

                if ( callback instanceof Function )
                    callback( success, data );
            });
        },


        //
        //  Methods
        //


        getItem: function ( itemId ) {
            return this.content.findBy( 'id', itemId ) || this.model.create({}).nullModel();
        },


        itemExists: function ( itemId ) {
            return this.content.findBy( 'id', itemId ) instanceof this.model;
        },


        reload: function () {

            if ( this.reloadInterval instanceof Number ) {

                Ember.run.later(this, function () {

                this.load();

                }, this.reloadInterval);
            }
        },


        setContent: function ( newContent ) {

            if ( newContent instanceof Array &&
                this.model instanceof Object &&
                this.model.create instanceof Function ) {

                Ember.run( this, function () {

                    for ( var i = 0; i < newContent.length; i++ )
                        newContent[ i ] = this.model.create( newContent[ i ] );


                    this.set( 'content', newContent );
                    this.trigger( 'onContentChange', newContent );
                });
            }
        },


        deleteItem: function ( itemId ) {

            Ember.run(this, function() {

                this.content.removeObject( this.getItem( itemId ) );
                this.trigger( 'onContentDelete' );
                this.trigger( 'onContentChange' );
            });
        }





    });
});