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
        nullModel: null,
        itemRequest: null,
        reloadInterval: null,


        //
        //  Initialization
        //


        init: function () {
            this._super();
            this.modelObserver();
            this.set( 'content', [] );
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


        createItem$: function ( item, callback ) {

            this.set( 'creatingItem', this.creatingItem + 1 );

            var that = this;

            Mist.ajax.POST( '/' + this.name, item, {
            }).success( function ( data ) {

                that.createItem( data );

            }).complete( function ( success, data ) {

                that.set( 'creatingItem', this.creatingItem - 1 );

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
            return this.content.findBy( 'id', itemId ) || this.nullModel;
        },


        itemExists: function ( itemId ) {
            return this.content.findBy( 'id', itemId ) instanceof this.model;
        },


        getRequestedItem: function() {
            return this.getItem( this.itemRequest );
        },


        reload: function () {

            if ( this.reloadInterval instanceof Number ) {

                Ember.run.later( this, function () {

                    this.load();

                }, this.reloadInterval );
            }
        },


        setContent: function ( newContent ) {

            if ( newContent instanceof Array ) {

                Ember.run( this, function () {

                    for ( var i = 0; i < newContent.length; i++ )
                        newContent[ i ] = this.model.create( newContent[ i ] );

                    this.set( 'content', newContent );
                    this.trigger( 'onContentChange' );
                });
            }
        },


        createItem: function ( item ) {

            Ember.run( this, function () {

                this.content.pushObject( this.model.create( item ) );
                this.trigger( 'onItemCreate', item );
                this.trigger( 'onContentChange' );
            });
        },


        deleteItem: function ( itemId ) {

            Ember.run( this, function () {

                this.content.removeObject( this.getItem( itemId ) );

                this.trigger( 'onItemDelete', itemId );
                this.trigger( 'onContentChange' );
            });
        },


        updateSelectedItems: function () {

            Ember.run( this, function () {

                var newSelectedItems = [];

                for ( var i = 0; i < this.content.length; i++ )

                    if ( this.content[ i ].selected )

                        newSelectedItems.push( this.content[ i ] );

                this.set( 'selectedItems', newSelectedItems );
                this.trigger( 'onSelectedItemsChange' );
            });
        },


        //
        //  Observers
        //


        modelObserver: function () {

            if ( ! ( this.model instanceof Object &&
                     this.model.create instanceof Function ) ) {

                // Create a dummy model to prevent code fromm crashing
                this.set( 'model' , {
                    create: function () { return {}; }
                });
            }

            this.set( 'nullModel', this.model.create() );

        }.observes( 'model' ),


        selectedItemsObserver: function () {

            Ember.run.once( this, 'updateSelectedItems' );

        }.observes( 'content.@each.selected' )
    });
});