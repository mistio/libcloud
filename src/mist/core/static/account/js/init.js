IS_CORE = true;

var loadApp = function(
                    callback,
                    TemplatesBuild,
                    Home,
                    Plan,
                    Feedback,
                    UserMenu,
                    MessageBox,
                    PlansController,
                    NotificationController,
                    DetailsController,
                    SubscriptionController,
                    SessionsController,
                    TokensController
                    ) {

    // Hide error boxes on page unload
    window.onbeforeunload = function() {
        $('.ui-loader').hide();
    };

    // Ember Application
    App.ready = callback;
    App = Ember.Application.create(App);
    window.Mist  = App;

    // Globals
    App.set('plans', PLANS ? PLANS : []);
    App.set('email', EMAIL);
    App.set('firstName', FIRST_NAME);
    App.set('lastName', LAST_NAME);
    App.set('country', COUNTRY);
    App.set('number_of_servers', NUMBER_OF_SERVERS);
    App.set('number_of_people', NUMBER_OF_PEOPLE);
    App.set('company_name', COMPANY_NAME);
    App.set('current_plan', CURRENT_PLAN);
    App.set('plan_records', USER_PLANS ? USER_PLANS : []);
    App.set('sessions', SESSIONS ? SESSIONS : []);
    App.set('tokens', TOKENS ? TOKENS : []);
    App.set('mon_count', MON_COUNT);
    App.set('promo_codes', PROMO_CODES);
    App.set('isClientMobile',
        (/iPhone|iPod|iPad|Android|BlackBerry|Windows Phone/)
        .test(navigator.userAgent)
    );

    // Check if current plan has expired
    if (App.current_plan &&  App.current_plan.has_expired) {
        App.set('current_plan', {
            title: 'Lite'
        });
    }

    // Ember controllers
    App.set('plansController', PlansController.create());
    App.set('detailsController', DetailsController.create());
    App.set('notificationController', NotificationController.create());
    App.set('subscriptionController', SubscriptionController.create());
    App.set('sessionsController', SessionsController.create());
    App.set('tokensController', TokensController.create());

    App.Router.map(function() {
        this.route('account');
        this.route('feedback');
    });

    App.Checkbox = Ember.Checkbox.extend({
        attributeBindings: [
            'name',
            'id',
            'data-inline'
        ],
    });

    App.TextField = Ember.TextField.extend({
        attributeBindings: [
            'name',
            'data-theme'
        ]
    });

    return App;
};
