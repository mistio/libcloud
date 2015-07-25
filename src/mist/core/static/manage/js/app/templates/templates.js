define('app/templates/templates', ['ember'], function() {
  return function (callback) {
    if (JS_BUILD) {
      require([
        'text!app/templates/application.hbs',
        'text!app/templates/confirmation.hbs',
        'text!app/templates/home.hbs',
        'text!app/templates/index.hbs',
        'text!app/templates/log_list.hbs',
        'text!app/templates/log_list_item.hbs',
        'text!app/templates/logs.hbs',
        'text!app/templates/promo.hbs',
        'text!app/templates/promo_create.hbs',
        'text!app/templates/promo_list.hbs',
        'text!app/templates/promo_list_item.hbs',
        'text!app/templates/promos.hbs',
        'text!app/templates/user.hbs',
        'text!app/templates/user_actions.hbs',
        'text!app/templates/user_list.hbs',
        'text!app/templates/user_list_item.hbs',
        'text!app/templates/users.hbs',
      ], function () {
        Ember.TEMPLATES['application'] = Ember.HTMLBars.compile(arguments[0]);
        Ember.TEMPLATES['confirmation'] = Ember.HTMLBars.compile(arguments[1]);
        Ember.TEMPLATES['home'] = Ember.HTMLBars.compile(arguments[2]);
        Ember.TEMPLATES['index'] = Ember.HTMLBars.compile(arguments[3]);
        Ember.TEMPLATES['log_list'] = Ember.HTMLBars.compile(arguments[4]);
        Ember.TEMPLATES['log_list_item'] = Ember.HTMLBars.compile(arguments[5]);
        Ember.TEMPLATES['logs'] = Ember.HTMLBars.compile(arguments[6]);
        Ember.TEMPLATES['promo'] = Ember.HTMLBars.compile(arguments[7]);
        Ember.TEMPLATES['promo_create'] = Ember.HTMLBars.compile(arguments[8]);
        Ember.TEMPLATES['promo_list'] = Ember.HTMLBars.compile(arguments[9]);
        Ember.TEMPLATES['promo_list_item'] = Ember.HTMLBars.compile(arguments[10]);
        Ember.TEMPLATES['promos'] = Ember.HTMLBars.compile(arguments[11]);
        Ember.TEMPLATES['user'] = Ember.HTMLBars.compile(arguments[12]);
        Ember.TEMPLATES['user_actions'] = Ember.HTMLBars.compile(arguments[13]);
        Ember.TEMPLATES['user_list'] = Ember.HTMLBars.compile(arguments[14]);
        Ember.TEMPLATES['user_list_item'] = Ember.HTMLBars.compile(arguments[15]);
        Ember.TEMPLATES['users'] = Ember.HTMLBars.compile(arguments[16]);
        callback();
      });
      return;
    }
Ember.TEMPLATES["application"] = Ember.HTMLBars.template({"compiler":[6,">= 2.0.0-beta.1"],"main":function(depth0,helpers,partials,data) {
  var stack1, buffer = '';
  stack1 = helpers._triageMustache.call(depth0, "outlet", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("\n");
  return buffer;
},"useData":true});

Ember.TEMPLATES["confirmation"] = Ember.HTMLBars.template({"compiler":[6,">= 2.0.0-beta.1"],"main":function(depth0,helpers,partials,data) {
  var stack1, escapeExpression=this.escapeExpression, buffer = '';
  data.buffer.push("<div id=\"confirmation-screen\" class=\"ui-popup-screen ui-screen-hidden ui-overlay-b\"></div>\n<div id=\"confirmation-popup\"\n     class=\"ui-popup-container ui-popup-hidden ui-body-inherit ui-overlay-shadow ui-corner-all\">\n\n    <div id=\"confirmation\"\n         class=\"ui-popup ui-corner-all\"\n         data-role=\"popup\"\n         data-enhanced=\"true\"\n         data-transition=\"flip\"\n         data-dismissible=\"false\">\n\n        <div data-role=\"header\" data-theme=\"b\">\n            <h1>");
  stack1 = helpers._triageMustache.call(depth0, "Mist.confirmationController.title", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("</h1>\n        </div>\n\n        <div role=\"main\" class=\"ui-content\">\n\n            <p>");
  stack1 = helpers._triageMustache.call(depth0, "Mist.confirmationController.text", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("</p>\n\n            <div class=\"ok-cancel\" data-role=\"controlgroup\" data-type=\"horizontal\">\n                <a class=\"ui-btn ui-corner-all ui-btn-b\" ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "confirm", false, {"name":"action","hash":{
    'target': ("view")
  },"hashTypes":{'target': "STRING"},"hashContexts":{'target': depth0},"types":["STRING","BOOLEAN"],"contexts":[depth0,depth0],"data":data})));
  data.buffer.push(">No</a>\n                <a class=\"ui-btn ui-corner-all ui-btn-a\" ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "confirm", true, {"name":"action","hash":{
    'target': ("view")
  },"hashTypes":{'target': "STRING"},"hashContexts":{'target': depth0},"types":["STRING","BOOLEAN"],"contexts":[depth0,depth0],"data":data})));
  data.buffer.push(">Yes</a>\n            </div>\n\n        </div>\n    </div>\n</div>\n");
  return buffer;
},"useData":true});

Ember.TEMPLATES["home"] = Ember.HTMLBars.template({"1":function(depth0,helpers,partials,data) {
  data.buffer.push("                        <div class=\"ajax-loader\"></div>\n");
  },"3":function(depth0,helpers,partials,data) {
  data.buffer.push("\n                        <div class=\"ajax-loader\"></div>\n\n");
  },"5":function(depth0,helpers,partials,data) {
  var stack1, buffer = '';
  stack1 = helpers.unless.call(depth0, "isClosed", {"name":"unless","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(6, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  return buffer;
},"6":function(depth0,helpers,partials,data) {
  var stack1, escapeExpression=this.escapeExpression, buffer = '';
  data.buffer.push("                                <li class=\"ui-bar-b incident\">\n                                    <a class=\"ui-icon-alert ui-btn ui-btn-icon-right\"\n                                        ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "incidentClicked", "", {"name":"action","hash":{
    'target': ("view")
  },"hashTypes":{'target': "STRING"},"hashContexts":{'target': depth0},"types":["STRING","ID"],"contexts":[depth0,depth0],"data":data})));
  data.buffer.push(">\n                                        <span class=\"machine\">\n                                            ");
  stack1 = helpers._triageMustache.call(depth0, "machineName", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push(":\n                                        </span>\n                                        <span class=\"rule-condition\">\n                                            ");
  stack1 = helpers._triageMustache.call(depth0, "ruleText", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("\n                                        </span>\n                                        <span class=\"time\">\n                                            ");
  stack1 = helpers._triageMustache.call(depth0, "prettyTime", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("\n                                        </span>\n                                        ");
  stack1 = helpers._triageMustache.call(depth0, "email", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("\n                                    </a>\n                                </li>\n");
  return buffer;
},"8":function(depth0,helpers,partials,data) {
  var stack1, escapeExpression=this.escapeExpression, buffer = '';
  data.buffer.push("                            <li class=\"ui-bar-a\">\n                                <a class=\"ui-icon-user ui-btn ui-btn-icon-right\"\n                                    ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "sessionClicked", "", {"name":"action","hash":{
    'target': ("view")
  },"hashTypes":{'target': "STRING"},"hashContexts":{'target': depth0},"types":["STRING","ID"],"contexts":[depth0,depth0],"data":data})));
  data.buffer.push(">\n                                    <span class=\"machine\">\n                                        ");
  stack1 = helpers._triageMustache.call(depth0, "email", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("\n                                    </span>\n                                    <span class=\"rule-condition\">\n                                        ");
  stack1 = helpers._triageMustache.call(depth0, "ruleText", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("\n                                    </span>\n                                    <span class=\"time\">\n                                        ");
  stack1 = helpers._triageMustache.call(depth0, "prettyTime", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("\n                                    </span>\n                                </a>\n                            </li>\n");
  return buffer;
},"10":function(depth0,helpers,partials,data) {
  var stack1, escapeExpression=this.escapeExpression, buffer = '';
  data.buffer.push("                            <li class=\"ui-bar-a\">\n                                <a class=\"ui-icon-carat-r ui-btn ui-btn-icon-right\"\n                                    ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "shellClicked", "", {"name":"action","hash":{
    'target': ("view")
  },"hashTypes":{'target': "STRING"},"hashContexts":{'target': depth0},"types":["STRING","ID"],"contexts":[depth0,depth0],"data":data})));
  data.buffer.push(">\n                                    <span class=\"machine\">\n                                        ");
  stack1 = helpers._triageMustache.call(depth0, "email", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push(":\n                                    </span>\n                                    <span class=\"rule-condition\">\n");
  stack1 = helpers.each.call(depth0, "logs", {"name":"each","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(11, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("                                    </span>\n                                    <span class=\"time\">\n                                        ");
  stack1 = helpers._triageMustache.call(depth0, "prettyTime", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("\n                                    </span>\n                                </a>\n                            </li>\n");
  return buffer;
},"11":function(depth0,helpers,partials,data) {
  var stack1, buffer = '';
  data.buffer.push("                                        ");
  stack1 = helpers._triageMustache.call(depth0, "host", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("\n");
  return buffer;
},"compiler":[6,">= 2.0.0-beta.1"],"main":function(depth0,helpers,partials,data) {
  var stack1, escapeExpression=this.escapeExpression, buffer = '';
  data.buffer.push("<div id=\"home-page\" data-role=\"page\" class=\"ui-page-active ui-page\">\n\n    <div class=\"ui-header ui-bar-b\">\n\n        <a class=\"ui-btn ui-btn-left ui-btn-icon-left ui-icon-carat-l\n            ui-corner-all responsive-button\" href=\"/\">mist.io</a>\n\n        <h1 class=\"ui-title\">mist.io - manage</h1>\n\n    </div>\n\n    <div role=\"main\" class=\"ui-content\" data-theme=\"a\">\n\n        <ul class=\"ui-listview ui-listview-inset ui-corner-all ui-shadow\">\n\n            <li class=\"ui-li-has-count ui-first-child\">\n\n                <a class=\"ui-btn ui-btn-icon-right ui-icon-carat-r\" href=\"#/users\">\n\n                    Users\n\n");
  stack1 = helpers['if'].call(depth0, "Mist.usersController.loading", {"name":"if","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(1, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("\n                    <span class=\"ui-li-count ui-body-a\">");
  stack1 = helpers._triageMustache.call(depth0, "Mist.usersController.model.length", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("</span>\n                </a>\n            </li>\n\n            <li class=\"ui-li-has-count\">\n\n                <a class=\"ui-btn ui-btn-icon-right ui-icon-carat-r\" href=\"#/promos\">\n\n                    Promos\n\n");
  stack1 = helpers['if'].call(depth0, "Mist.promosController.loading", {"name":"if","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(3, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("                    <span class=\"ui-li-count ui-body-a\">");
  stack1 = helpers._triageMustache.call(depth0, "Mist.promosController.model.length", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("</span>\n                </a>\n            </li>\n\n            <li class=\"ui-li-has-count ui-last-child\">\n\n                <a class=\"ui-btn ui-btn-icon-right ui-icon-carat-r\" href=\"#/logs\">\n\n                    Logs\n\n");
  stack1 = helpers['if'].call(depth0, "Mist.logsController.loading", {"name":"if","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(3, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("\n                </a>\n            </li>\n        </ul>\n\n        <div class=\"ui-grid-b\">\n            <div ");
  data.buffer.push(escapeExpression(helpers['bind-attr'].call(depth0, {"name":"bind-attr","hash":{
    'class': ("view.hasIncidents::no-width :ui-block-a")
  },"hashTypes":{'class': "STRING"},"hashContexts":{'class': depth0},"types":[],"contexts":[],"data":data})));
  data.buffer.push(">\n                <div class=\"ui-body\">\n                    <ul class=\"ui-listview ui-listview-inset ui-corner-all ui-shadow incidents header\">\n                        <li class=\"ui-li-divider ui-bar-a ui-first-child\">Incidents</li>\n                        <li class=\"ui-li-divider ui-bar-a ui--child\" style=\"display:none;\"></li>\n                    </ul>\n                    <ul class=\"ui-listview ui-listview-inset ui-corner-all ui-shadow incidents\">\n");
  stack1 = helpers.each.call(depth0, "Mist.openIncidents", {"name":"each","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(5, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("                    </ul>\n                </div>\n            </div>\n            <div ");
  data.buffer.push(escapeExpression(helpers['bind-attr'].call(depth0, {"name":"bind-attr","hash":{
    'class': ("view.hasSessions::no-width :ui-block-b")
  },"hashTypes":{'class': "STRING"},"hashContexts":{'class': depth0},"types":[],"contexts":[],"data":data})));
  data.buffer.push(">\n                <div class=\"ui-body\">\n                    <ul class=\"ui-listview ui-listview-inset ui-corner-all ui-shadow incidents header\">\n                        <li class=\"ui-li-divider ui-bar-a ui-first-child\">Sessions</li>\n                        <li class=\"ui-li-divider ui-bar-a ui--child\" style=\"display:none;\"></li>\n                    </ul>\n                    <ul class=\"ui-listview ui-listview-inset ui-corner-all ui-shadow incidents\">\n");
  stack1 = helpers.each.call(depth0, "Mist.openSessions", {"name":"each","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(8, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("                    </ul>\n                </div>\n            </div>\n            <div ");
  data.buffer.push(escapeExpression(helpers['bind-attr'].call(depth0, {"name":"bind-attr","hash":{
    'class': ("view.hasShells::no-width :ui-block-b")
  },"hashTypes":{'class': "STRING"},"hashContexts":{'class': depth0},"types":[],"contexts":[],"data":data})));
  data.buffer.push(">\n                <div class=\"ui-body\">\n                    <ul class=\"ui-listview ui-listview-inset ui-corner-all ui-shadow incidents header\">\n                        <li class=\"ui-li-divider ui-bar-a ui-first-child\">Shells</li>\n                        <li class=\"ui-li-divider ui-bar-a ui--child\" style=\"display:none;\"></li>\n                    </ul>\n                    <ul class=\"ui-listview ui-listview-inset ui-corner-all ui-shadow incidents\">\n");
  stack1 = helpers.each.call(depth0, "Mist.openShells", {"name":"each","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(10, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("                    </ul>\n                </div>\n            </div>\n        </div>\n    </div>\n</div>\n");
  return buffer;
},"useData":true});

Ember.TEMPLATES["index"] = Ember.HTMLBars.template({"compiler":[6,">= 2.0.0-beta.1"],"main":function(depth0,helpers,partials,data) {
  var escapeExpression=this.escapeExpression, buffer = '';
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "home", {"name":"view","hash":{},"hashTypes":{},"hashContexts":{},"types":["STRING"],"contexts":[depth0],"data":data})));
  data.buffer.push("\n");
  return buffer;
},"useData":true});

Ember.TEMPLATES["log_list"] = Ember.HTMLBars.template({"1":function(depth0,helpers,partials,data) {
  data.buffer.push("            <div class=\"ajax-loader\"></div>\n");
  },"3":function(depth0,helpers,partials,data) {
  var escapeExpression=this.escapeExpression, buffer = '';
  data.buffer.push("                ");
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "Mist.logListItemView", {"name":"view","hash":{
    'logBinding': ("this")
  },"hashTypes":{'logBinding': "STRING"},"hashContexts":{'logBinding': depth0},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("\n");
  return buffer;
},"5":function(depth0,helpers,partials,data) {
  data.buffer.push("            <div class=\"no-logs\"></div>\n");
  },"compiler":[6,">= 2.0.0-beta.1"],"main":function(depth0,helpers,partials,data) {
  var stack1, escapeExpression=this.escapeExpression, buffer = '';
  data.buffer.push("<div id=\"log-list-page\" data-role=\"page\" class=\"ui-page-active ui-page ui-page-theme-a\">\n\n    <div class=\"ui-header ui-bar-b\">\n\n        <a class=\"ui-btn ui-btn-left ui-btn-icon-left ui-icon-home\n            ui-corner-all responsive-button\" href=\"#\">Home</a>\n\n        <h1 class=\"ui-title\">Logs</h1>\n\n    </div>\n\n    <div role=\"main\" class=\"ui-content\" data-theme=\"c\">\n\n        <div class=\"filter-wrapper\">\n            <fieldset data-role=\"controlgroup\" data-type=\"horizontal\">\n\n                <input name=\"event\"\n                    id=\"event-all\"\n                    data-mini=\"true\"\n                    value=\"on\"\n                    checked=\"checked\"\n                    type=\"radio\"\n                    ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "updateFilterFlags", "all", {"name":"action","hash":{
    'target': ("view"),
    'on': ("change")
  },"hashTypes":{'target': "STRING",'on': "STRING"},"hashContexts":{'target': depth0,'on': depth0},"types":["STRING","STRING"],"contexts":[depth0,depth0],"data":data})));
  data.buffer.push(">\n                <label for=\"event-all\">All</label>\n\n                <input name=\"event\"\n                    id=\"event-jobs\"\n                    data-mini=\"true\"\n                    value=\"off\"\n                    type=\"radio\"\n                    ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "updateFilterFlags", "job", {"name":"action","hash":{
    'target': ("view"),
    'on': ("change")
  },"hashTypes":{'target': "STRING",'on': "STRING"},"hashContexts":{'target': depth0,'on': depth0},"types":["STRING","STRING"],"contexts":[depth0,depth0],"data":data})));
  data.buffer.push(">\n                <label for=\"event-jobs\">Jobs</label>\n\n                <input name=\"event\"\n                    id=\"event-requests\"\n                    data-mini=\"true\"\n                    value=\"off\"\n                    type=\"radio\"\n                    ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "updateFilterFlags", "request", {"name":"action","hash":{
    'target': ("view"),
    'on': ("change")
  },"hashTypes":{'target': "STRING",'on': "STRING"},"hashContexts":{'target': depth0,'on': depth0},"types":["STRING","STRING"],"contexts":[depth0,depth0],"data":data})));
  data.buffer.push(">\n                <label for=\"event-requests\">Requests</label>\n\n                <input name=\"event\"\n                    id=\"event-incidents\"\n                    data-mini=\"true\"\n                    value=\"off\"\n                    type=\"radio\"\n                    ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "updateFilterFlags", "incident", {"name":"action","hash":{
    'target': ("view"),
    'on': ("change")
  },"hashTypes":{'target': "STRING",'on': "STRING"},"hashContexts":{'target': depth0,'on': depth0},"types":["STRING","STRING"],"contexts":[depth0,depth0],"data":data})));
  data.buffer.push(">\n                <label for=\"event-incidents\">Incidents</label>\n\n                <input name=\"event\"\n                    id=\"event-sessions\"\n                    data-mini=\"true\"\n                    value=\"off\"\n                    type=\"radio\"\n                    ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "updateFilterFlags", "session", {"name":"action","hash":{
    'target': ("view"),
    'on': ("change")
  },"hashTypes":{'target': "STRING",'on': "STRING"},"hashContexts":{'target': depth0,'on': depth0},"types":["STRING","STRING"],"contexts":[depth0,depth0],"data":data})));
  data.buffer.push(">\n                <label for=\"event-sessions\">Sessions</label>\n\n                <input name=\"event\"\n                    id=\"event-shell\"\n                    data-mini=\"true\"\n                    value=\"off\"\n                    type=\"radio\"\n                    ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "updateFilterFlags", "shell", {"name":"action","hash":{
    'target': ("view"),
    'on': ("change")
  },"hashTypes":{'target': "STRING",'on': "STRING"},"hashContexts":{'target': depth0,'on': depth0},"types":["STRING","STRING"],"contexts":[depth0,depth0],"data":data})));
  data.buffer.push(">\n                <label for=\"event-shell\">Shell</label>\n\n                <input name=\"event\"\n                    id=\"event-error\"\n                    data-mini=\"true\"\n                    value=\"off\"\n                    type=\"radio\"\n                    ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "updateFilterFlags", "error", {"name":"action","hash":{
    'target': ("view"),
    'on': ("change")
  },"hashTypes":{'target': "STRING",'on': "STRING"},"hashContexts":{'target': depth0,'on': depth0},"types":["STRING","STRING"],"contexts":[depth0,depth0],"data":data})));
  data.buffer.push(">\n                <label for=\"event-error\">Errors</label>\n            </fieldset>\n            ");
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "Mist.TextField", {"name":"view","hash":{
    'placeholder': ("Filter logs..."),
    'valueBinding': ("view.filterString"),
    'id': ("log-filter")
  },"hashTypes":{'placeholder': "STRING",'valueBinding': "STRING",'id': "STRING"},"hashContexts":{'placeholder': depth0,'valueBinding': depth0,'id': depth0},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("\n        </div>\n\n");
  stack1 = helpers['if'].call(depth0, "view.searching", {"name":"if","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(1, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("\n        <ul class=\"ui-listview ui-listview-inset ui-corner-all ui-shadow\"\n            data-role=\"listview\"\n            data-enhanced=\"true\"\n            data-inset=\"true\">\n");
  stack1 = helpers.each.call(depth0, "Mist.logsController.model", {"name":"each","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(3, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("        </ul>\n\n");
  stack1 = helpers['if'].call(depth0, "view.fetchingHistory", {"name":"if","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(1, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("\n");
  stack1 = helpers['if'].call(depth0, "view.noMoreLogs", {"name":"if","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(5, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("        <div class=\"mid-padding\"></div>\n    </div>\n</div>\n");
  return buffer;
},"useData":true});

Ember.TEMPLATES["log_list_item"] = Ember.HTMLBars.template({"1":function(depth0,helpers,partials,data) {
  var escapeExpression=this.escapeExpression, buffer = '';
  data.buffer.push(": ");
  data.buffer.push(escapeExpression(helpers.unbound.call(depth0, "view.log.condition", {"name":"unbound","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("\n");
  return buffer;
},"3":function(depth0,helpers,partials,data) {
  data.buffer.push("                    <div class=\"ui-btn-icon-notext ui-icon-alert error\"></div>\n");
  },"5":function(depth0,helpers,partials,data) {
  var escapeExpression=this.escapeExpression, buffer = '';
  data.buffer.push("                    <div class=\"tag\">");
  data.buffer.push(escapeExpression(helpers.unbound.call(depth0, "view.filteredEmail", {"name":"unbound","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("</div>\n");
  return buffer;
},"7":function(depth0,helpers,partials,data) {
  var stack1, escapeExpression=this.escapeExpression, buffer = '';
  data.buffer.push("            <tr>\n                <td>User</td>\n                <td>\n                    <a ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "userClicked", {"name":"action","hash":{
    'target': ("view")
  },"hashTypes":{'target': "STRING"},"hashContexts":{'target': depth0},"types":["STRING"],"contexts":[depth0],"data":data})));
  data.buffer.push(">\n                        ");
  stack1 = helpers._triageMustache.call(depth0, "view.filteredEmail", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("\n                    </a>\n                </td>\n            </tr>\n");
  return buffer;
},"9":function(depth0,helpers,partials,data) {
  var stack1, buffer = '';
  data.buffer.push("            <tr>\n                <td>Backend Title</td>\n                <td>");
  stack1 = helpers._triageMustache.call(depth0, "view.backendTitle", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("</td>\n            </tr>\n");
  return buffer;
},"11":function(depth0,helpers,partials,data) {
  var escapeExpression=this.escapeExpression, buffer = '';
  data.buffer.push("                <tr>\n                    <td>");
  data.buffer.push(escapeExpression(helpers.unbound.call(depth0, "key", {"name":"unbound","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("</td>\n                    <td>");
  data.buffer.push(escapeExpression(helpers.unbound.call(depth0, "value", {"name":"unbound","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("</td>\n                </tr>\n");
  return buffer;
},"compiler":[6,">= 2.0.0-beta.1"],"main":function(depth0,helpers,partials,data) {
  var stack1, escapeExpression=this.escapeExpression, buffer = '';
  data.buffer.push("<span ");
  data.buffer.push(escapeExpression(helpers['bind-attr'].call(depth0, {"name":"bind-attr","hash":{
    'class': ("view.collapsedClass")
  },"hashTypes":{'class': "STRING"},"hashContexts":{'class': depth0},"types":[],"contexts":[],"data":data})));
  data.buffer.push(">\n    <a class=\"ui-btn\" ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "toggleCollapse", {"name":"action","hash":{
    'target': ("view")
  },"hashTypes":{'target': "STRING"},"hashContexts":{'target': depth0},"types":["STRING"],"contexts":[depth0],"data":data})));
  data.buffer.push(">\n\n        <div class=\"ui-grid-b\">\n            <div class=\"ui-block-a\">\n                <div>\n                    ");
  data.buffer.push(escapeExpression(helpers.unbound.call(depth0, "view.formatedAction", {"name":"unbound","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data})));
  stack1 = helpers['if'].call(depth0, "view.isIncident", {"name":"if","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(1, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("                </div>\n");
  stack1 = helpers['if'].call(depth0, "view.log.error", {"name":"if","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(3, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("            </div>\n            <div class=\"ui-block-b\">\n                <div class=\"tag\">");
  data.buffer.push(escapeExpression(helpers.unbound.call(depth0, "view.log.type", {"name":"unbound","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("</div>\n");
  stack1 = helpers['if'].call(depth0, "view.filteredEmail", {"name":"if","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(5, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("            </div>\n            <div class=\"ui-block-c\">\n                <div>");
  stack1 = helpers._triageMustache.call(depth0, "view.prettyTime", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("</div>\n            </div>\n        </div>\n    </a>\n\n    <div class=\"details info-table\">\n        <table>\n            <tr>\n                <td>Date</td>\n                <td>");
  data.buffer.push(escapeExpression(helpers.unbound.call(depth0, "view.fullPrettyTime", {"name":"unbound","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("</td>\n            </tr>\n");
  stack1 = helpers['if'].call(depth0, "view.filteredEmail", {"name":"if","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(7, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  stack1 = helpers['if'].call(depth0, "view.backendTitle", {"name":"if","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(9, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  stack1 = helpers.each.call(depth0, "view.details", {"name":"each","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(11, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("        </table>\n    </div>\n</span>");
  return buffer;
},"useData":true});

Ember.TEMPLATES["logs"] = Ember.HTMLBars.template({"compiler":[6,">= 2.0.0-beta.1"],"main":function(depth0,helpers,partials,data) {
  var escapeExpression=this.escapeExpression, buffer = '';
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "logs", {"name":"view","hash":{},"hashTypes":{},"hashContexts":{},"types":["STRING"],"contexts":[depth0],"data":data})));
  data.buffer.push("\n");
  return buffer;
},"useData":true});

Ember.TEMPLATES["promo"] = Ember.HTMLBars.template({"1":function(depth0,helpers,partials,data) {
  var stack1, buffer = '';
  data.buffer.push("                            <span>");
  stack1 = helpers._triageMustache.call(depth0, "", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push(" &nbsp&nbsp</span>\n");
  return buffer;
},"3":function(depth0,helpers,partials,data) {
  var stack1, buffer = '';
  data.buffer.push("        <div id=\"promo-users\" data-role=\"collapsible\">\n            <h3>Users (");
  stack1 = helpers._triageMustache.call(depth0, "view.promo.users.length", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push(")</h3>\n            <table class=\"info-table\">\n");
  stack1 = helpers.each.call(depth0, "view.promo.users", {"name":"each","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(4, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("            </table>\n        </div>\n");
  return buffer;
},"4":function(depth0,helpers,partials,data) {
  var stack1, escapeExpression=this.escapeExpression, buffer = '';
  data.buffer.push("                <tr>\n                    <td>\n                        <a ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "userClicked", "", {"name":"action","hash":{
    'target': ("view")
  },"hashTypes":{'target': "STRING"},"hashContexts":{'target': depth0},"types":["STRING","ID"],"contexts":[depth0,depth0],"data":data})));
  data.buffer.push(">\n                            ");
  stack1 = helpers._triageMustache.call(depth0, "", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("\n                        </a>\n                    </td>\n                </tr>\n");
  return buffer;
},"compiler":[6,">= 2.0.0-beta.1"],"main":function(depth0,helpers,partials,data) {
  var stack1, escapeExpression=this.escapeExpression, buffer = '';
  data.buffer.push("<div id=\"promo-page\" data-role=\"page\" class=\"ui-page-active\">\n\n    <div data-role=\"header\" data-theme=\"b\">\n\n        <a class=\"responsive-button\" data-icon=\"carat-l\" href=\"#/promos\">Promos</a>\n\n        <h1>");
  stack1 = helpers._triageMustache.call(depth0, "view.promo.title", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("</h1>\n\n    </div>\n\n    <div role=\"main\" class=\"ui-content\" data-theme=\"a\">\n\n        <div data-role=\"collapsible\" data-collapsed=\"false\">\n            <h3>Promo Info</h3>\n            <table class=\"info-table\">\n                <tr>\n                    <td>Description</td>\n                    <td>");
  stack1 = helpers._triageMustache.call(depth0, "view.promo.description", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("</td>\n                </tr>\n                <tr>\n                    <td>Discount</td>\n                    <td>");
  stack1 = helpers._triageMustache.call(depth0, "view.promo.discount", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push(" %</td>\n                </tr>\n                <tr>\n                    <td>Duration</td>\n                    <td>");
  stack1 = helpers._triageMustache.call(depth0, "view.promo.duration", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push(" days</td>\n                </tr>\n                <tr>\n                    <td>Expiration</td>\n                    <td>");
  stack1 = helpers._triageMustache.call(depth0, "view.promo.expiration", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("</td>\n                </tr>\n                <tr>\n                    <td>Full link</td>\n                    <td>");
  stack1 = helpers._triageMustache.call(depth0, "Mist.baseUrl", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("/?p=");
  stack1 = helpers._triageMustache.call(depth0, "view.promo.urlToken", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("</td>\n                </tr>\n                <tr>\n                    <td>Max number of users</td>\n                    <td>");
  stack1 = helpers._triageMustache.call(depth0, "view.promo.maxUsers", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("</td>\n                </tr>\n                <tr>\n                    <td>Plans</td>\n                    <td>\n");
  stack1 = helpers.each.call(depth0, "view.promo.plans", {"name":"each","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(1, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("                    </td>\n                </tr>\n                <tr>\n                    <td>Stripe Id</td>\n                    <td>");
  stack1 = helpers._triageMustache.call(depth0, "view.promo.stripeCouponId", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("</td>\n                </tr>\n                <tr>\n                    <td>Url token</td>\n                    <td>");
  stack1 = helpers._triageMustache.call(depth0, "view.promo.urlToken", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("</td>\n                </tr>\n            </table>\n        </div>\n\n");
  stack1 = helpers['if'].call(depth0, "view.promo.users.length", {"name":"if","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(3, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("\n        <div class=\"mid-padding\"></div>\n\n    </div>\n\n    ");
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "Mist.confirmationView", {"name":"view","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("\n\n    <div data-role=\"footer\" data-theme=\"b\">\n        <a class=\"ui-btn ui-corner-all ui-btn-icon-left ui-icon-delete\"\n                ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "deleteClicked", {"name":"action","hash":{
    'target': ("view")
  },"hashTypes":{'target': "STRING"},"hashContexts":{'target': depth0},"types":["STRING"],"contexts":[depth0],"data":data})));
  data.buffer.push(">Delete</a>\n    </div>\n\n</div>\n");
  return buffer;
},"useData":true});

Ember.TEMPLATES["promo_create"] = Ember.HTMLBars.template({"1":function(depth0,helpers,partials,data) {
  data.buffer.push("                <div class=\"ajax-loader\"></div>\n");
  },"compiler":[6,">= 2.0.0-beta.1"],"main":function(depth0,helpers,partials,data) {
  var stack1, escapeExpression=this.escapeExpression, buffer = '';
  data.buffer.push("<div id=\"promo-create\" data-role=\"panel\" data-position=\"right\" data-display=\"overlay\"\n    class=\"side-panel ui-panel ui-panel-position-right ui-panel-display-overlay\n    ui-body-inherit ui-panel-animate ui-panel-closed\">\n\n    <div class=\"ui-panel-inner\">\n\n        <div class=\"ui-header ui-bar-b\">\n            <h1 class=\"ui-title\">Create Promo</h1>\n        </div>\n\n        <div role=\"main\" class=\"content\" data-theme=\"a\">\n\n            <!--\n                Plan Title\n            -->\n\n            <label for=\"promo-title\">Title:</label>\n            ");
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "Mist.TextField", {"name":"view","hash":{
    'valueBinding': ("Mist.promoCreateController.newPromo.title"),
    'id': ("promo-title")
  },"hashTypes":{'valueBinding': "STRING",'id': "STRING"},"hashContexts":{'valueBinding': depth0,'id': depth0},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("\n\n\n            <label for=\"promo-discount\">Discount: <span>(%)</span></label>\n            ");
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "Mist.TextField", {"name":"view","hash":{
    'valueBinding': ("Mist.promoCreateController.newPromo.discount"),
    'id': ("promo-discount")
  },"hashTypes":{'valueBinding': "STRING",'id': "STRING"},"hashContexts":{'valueBinding': depth0,'id': depth0},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("\n\n\n            <label for=\"#promo-duration\">Duration: <span>(days)</span></label>\n            ");
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "Mist.TextField", {"name":"view","hash":{
    'valueBinding': ("Mist.promoCreateController.newPromo.duration"),
    'id': ("promo-duration")
  },"hashTypes":{'valueBinding': "STRING",'id': "STRING"},"hashContexts":{'valueBinding': depth0,'id': depth0},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("\n\n\n            <label for=\"#promo-users\">Maximum users:</label>\n            ");
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "Mist.TextField", {"name":"view","hash":{
    'valueBinding': ("Mist.promoCreateController.newPromo.maxUsers"),
    'id': ("promo-users")
  },"hashTypes":{'valueBinding': "STRING",'id': "STRING"},"hashContexts":{'valueBinding': depth0,'id': depth0},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("\n\n\n            <label for=\"promo-day\">Expiration date:</label>\n            <div id=\"promo-timepicker\">\n                ");
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "Mist.TextField", {"name":"view","hash":{
    'valueBinding': ("Mist.promoCreateController.newPromo.expiration.day"),
    'placeholder': ("day"),
    'class': ("date")
  },"hashTypes":{'valueBinding': "STRING",'placeholder': "STRING",'class': "STRING"},"hashContexts":{'valueBinding': depth0,'placeholder': depth0,'class': depth0},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("\n                ");
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "Mist.TextField", {"name":"view","hash":{
    'valueBinding': ("Mist.promoCreateController.newPromo.expiration.month"),
    'placeholder': ("month"),
    'class': ("date")
  },"hashTypes":{'valueBinding': "STRING",'placeholder': "STRING",'class': "STRING"},"hashContexts":{'valueBinding': depth0,'placeholder': depth0,'class': depth0},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("\n                ");
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "Mist.TextField", {"name":"view","hash":{
    'valueBinding': ("Mist.promoCreateController.newPromo.expiration.year"),
    'placeholder': ("year"),
    'class': ("date")
  },"hashTypes":{'valueBinding': "STRING",'placeholder': "STRING",'class': "STRING"},"hashContexts":{'valueBinding': depth0,'placeholder': depth0,'class': depth0},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("\n            </div>\n\n            <label>Plans:</label>\n            <div class=\"ui-controlgroup ui-controlgroup-vertical ui-corner-all\">\n                <div class=\"ui-controlgroup-controls\">\n                    <label>");
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "Mist.Checkbox", {"name":"view","hash":{
    'checkedBinding': ("Mist.promoCreateController.newPromo.hasBasic"),
    'data-mini': ("true")
  },"hashTypes":{'checkedBinding': "STRING",'data-mini': "STRING"},"hashContexts":{'checkedBinding': depth0,'data-mini': depth0},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("\n                            Basic\n                    </label>\n                    <label>");
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "Mist.Checkbox", {"name":"view","hash":{
    'checkedBinding': ("Mist.promoCreateController.newPromo.hasStartup"),
    'data-mini': ("true")
  },"hashTypes":{'checkedBinding': "STRING",'data-mini': "STRING"},"hashContexts":{'checkedBinding': depth0,'data-mini': depth0},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("\n                            Startup\n                    </label>\n                </div>\n            </div>\n\n\n            <label>Other options:</label>\n            <div class=\"ui-controlgroup ui-controlgroup-vertical ui-corner-all\">\n                <div class=\"ui-controlgroup-controls\">\n                    <label>");
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "Mist.Checkbox", {"name":"view","hash":{
    'checkedBinding': ("Mist.promoCreateController.newPromo.sendToPurchase"),
    'data-mini': ("true")
  },"hashTypes":{'checkedBinding': "STRING",'data-mini': "STRING"},"hashContexts":{'checkedBinding': depth0,'data-mini': depth0},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("\n                            Redirect to account page after registration\n                    </label>\n                    <label>");
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "Mist.Checkbox", {"name":"view","hash":{
    'checkedBinding': ("Mist.promoCreateController.newPromo.useStripe"),
    'data-mini': ("true")
  },"hashTypes":{'checkedBinding': "STRING",'data-mini': "STRING"},"hashContexts":{'checkedBinding': depth0,'data-mini': depth0},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("\n                            Require credit card\n                    </label>\n                </div>\n            </div>\n\n\n");
  stack1 = helpers['if'].call(depth0, "Mist.promosController.creatingPromo", {"name":"if","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(1, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("\n\n            <div class=\"ok-cancel ui-grid-a\">\n                <div class=\"ui-block-a\">\n                    <a class=\"ui-btn ui-corner-all ui-btn-a\" ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "backClicked", {"name":"action","hash":{
    'target': ("view")
  },"hashTypes":{'target': "STRING"},"hashContexts":{'target': depth0},"types":["STRING"],"contexts":[depth0],"data":data})));
  data.buffer.push(">Back</a>\n                </div>\n                <div class=\"ui-block-b\">\n                    <a class=\"ui-btn ui-corner-all ui-btn-b\" ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "createClicked", {"name":"action","hash":{
    'target': ("view")
  },"hashTypes":{'target': "STRING"},"hashContexts":{'target': depth0},"types":["STRING"],"contexts":[depth0],"data":data})));
  data.buffer.push(">Create</a>\n                </div>\n            </div>\n        </div>\n    </div>\n</div>\n");
  return buffer;
},"useData":true});

Ember.TEMPLATES["promo_list"] = Ember.HTMLBars.template({"1":function(depth0,helpers,partials,data) {
  var escapeExpression=this.escapeExpression, buffer = '';
  data.buffer.push("                ");
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "Mist.promoListItemView", {"name":"view","hash":{
    'class': ("checkbox-link"),
    'promoBinding': ("this")
  },"hashTypes":{'class': "STRING",'promoBinding': "STRING"},"hashContexts":{'class': depth0,'promoBinding': depth0},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("\n");
  return buffer;
},"compiler":[6,">= 2.0.0-beta.1"],"main":function(depth0,helpers,partials,data) {
  var stack1, escapeExpression=this.escapeExpression, buffer = '';
  data.buffer.push("<div id=\"promo-list-page\" class=\"ui-page-active ui-page ui-page-theme-a\">\n\n    <div class=\"ui-header ui-bar-b\">\n\n        <a class=\"ui-btn ui-btn-left ui-btn-icon-left ui-icon-home\n            ui-corner-all responsive-button\" href=\"#\">Home</a>\n\n        <h1 class=\"ui-title\">Promos</h1>\n\n    </div>\n\n    <div role=\"main\" class=\"ui-content\" data-theme=\"c\">\n\n        <a id=\"select-promos-btn\"\n           class=\"ui-btn ui-corner-all ui-btn-a ui-btn-icon-right ui-icon-arrow-d responsive-button\"\n           ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "selectClicked", {"name":"action","hash":{
    'target': ("view")
  },"hashTypes":{'target': "STRING"},"hashContexts":{'target': depth0},"types":["STRING"],"contexts":[depth0],"data":data})));
  data.buffer.push(">Select\n        </a>\n\n        <a id=\"create-promo-btn\"\n           class=\"ui-btn ui-corner-all ui-btn-b ui-btn-icon-right ui-icon-plus responsive-button\"\n           ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "createClicked", {"name":"action","hash":{
    'target': ("view")
  },"hashTypes":{'target': "STRING"},"hashContexts":{'target': depth0},"types":["STRING"],"contexts":[depth0],"data":data})));
  data.buffer.push(">Create\n        </a>\n\n        <form class=\"ui-filterable\">\n            <div class=\"ui-input-search ui-body-inherit ui-corner-all ui-shadow-inset ui-input-has-clear\">\n                <input id=\"promo-filter\" placeholder=\"Filter promos...\" data-inset=\"false\"\n                    data-enhanced=\"true\" data-type=\"search\">\n                <a class=\"ui-input-clear ui-btn ui-icon-delete ui-btn-icon-notext\n                    ui-corner-allui-input-clear-hidden\"></a>\n            </div>\n        </form>\n\n        <ul class=\"checkbox-list ui-listview ui-listview-inset ui-corner-all ui-shadow\"\n            data-role=\"listview\"\n            data-filter=\"true\"\n            data-enhanced=\"true\"\n            data-input=\"#promo-filter\"\n            data-inset=\"true\">\n");
  stack1 = helpers.each.call(depth0, "Mist.promosController.model", {"name":"each","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(1, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("        </ul>\n\n        <div class=\"mid-padding\"></div>\n\n    </div>\n\n    ");
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "Mist.promoCreateView", {"name":"view","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("\n\n    ");
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "Mist.confirmationView", {"name":"view","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("\n\n    <div id=\"select-promos-screen\" class=\"ui-popup-screen ui-screen-hidden ui-overlay-b\"></div>\n    <div id=\"select-promos-popup\"\n         class=\"ui-popup-container ui-popup-hidden ui-body-inherit ui-overlay-shadow\">\n\n        <div id=\"select-promos\"\n             class=\"ui-popup\"\n             data-role=\"popup\"\n             data-enhanced=\"true\"\n             data-transition=\"flip\"\n             data-position-to=\"#select-promos-btn\">\n\n            <ul data-role='listview'>\n                <li data-icon=\"false\">\n                    <a ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "selectionModeClicked", true, {"name":"action","hash":{
    'target': ("view")
  },"hashTypes":{'target': "STRING"},"hashContexts":{'target': depth0},"types":["STRING","BOOLEAN"],"contexts":[depth0,depth0],"data":data})));
  data.buffer.push(">All</a>\n                </li>\n                <li data-icon=\"false\">\n                    <a ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "selectionModeClicked", false, {"name":"action","hash":{
    'target': ("view")
  },"hashTypes":{'target': "STRING"},"hashContexts":{'target': depth0},"types":["STRING","BOOLEAN"],"contexts":[depth0,depth0],"data":data})));
  data.buffer.push(">None</a>\n                </li>\n            </ul>\n        </div>\n    </div>\n\n    <div class=\"ui-footer ui-bar-b\">\n        <a class=\"ui-btn ui-corner-all ui-btn-icon-left ui-icon-delete\"\n                ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "deleteClicked", {"name":"action","hash":{
    'target': ("view")
  },"hashTypes":{'target': "STRING"},"hashContexts":{'target': depth0},"types":["STRING"],"contexts":[depth0],"data":data})));
  data.buffer.push(">Delete</a>\n    </div>\n\n</div>\n");
  return buffer;
},"useData":true});

Ember.TEMPLATES["promo_list_item"] = Ember.HTMLBars.template({"1":function(depth0,helpers,partials,data) {
  data.buffer.push("                active\n");
  },"compiler":[6,">= 2.0.0-beta.1"],"main":function(depth0,helpers,partials,data) {
  var stack1, escapeExpression=this.escapeExpression, buffer = '';
  data.buffer.push("<div class=\"ui-checkbox\">\n    <label class=\"ui-btn ui-corner-all ui-btn-inherit ui-btn-icon-left ui-checkbox-off\"\n        ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "checkboxClicked", {"name":"action","hash":{
    'target': ("view")
  },"hashTypes":{'target': "STRING"},"hashContexts":{'target': depth0},"types":["STRING"],"contexts":[depth0],"data":data})));
  data.buffer.push("></label>\n</div>\n\n<a class=\"ui-btn ui-btn-icon-right ui-icon-carat-r\" ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "linkClicked", {"name":"action","hash":{
    'target': ("view")
  },"hashTypes":{'target': "STRING"},"hashContexts":{'target': depth0},"types":["STRING"],"contexts":[depth0],"data":data})));
  data.buffer.push(">\n\n    <div class=\"ui-grid-a\">\n        <div class=\"ui-block-a promo-name\">");
  data.buffer.push(escapeExpression(helpers.unbound.call(depth0, "view.promo.title", {"name":"unbound","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("</div>\n        <div class=\"ui-block-b\">\n");
  stack1 = helpers['if'].call(depth0, "view.promo.isActive", {"name":"if","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(1, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("        </div>\n    </div>\n\n</a>\n");
  return buffer;
},"useData":true});

Ember.TEMPLATES["promos"] = Ember.HTMLBars.template({"compiler":[6,">= 2.0.0-beta.1"],"main":function(depth0,helpers,partials,data) {
  var escapeExpression=this.escapeExpression, buffer = '';
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "promos", {"name":"view","hash":{},"hashTypes":{},"hashContexts":{},"types":["STRING"],"contexts":[depth0],"data":data})));
  data.buffer.push("\n");
  return buffer;
},"useData":true});

Ember.TEMPLATES["user"] = Ember.HTMLBars.template({"1":function(depth0,helpers,partials,data) {
  var stack1, buffer = '';
  stack1 = helpers['if'].call(depth0, "Mist.usersController.loading", {"name":"if","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(2, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  return buffer;
},"2":function(depth0,helpers,partials,data) {
  data.buffer.push("                <div class=\"visible-loader ui-loader ui-corner-all ui-body-b ui-loader-verbose\">\r\n                    <span class=\"ui-icon-loading\"></span>\r\n                    <h1>Loading user</h1>\r\n                </div>\r\n");
  },"4":function(depth0,helpers,partials,data) {
  var stack1, buffer = '';
  data.buffer.push("                            , using promo \"");
  stack1 = helpers._triageMustache.call(depth0, "view.user.plan.promo_code", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("\"\r\n");
  return buffer;
},"6":function(depth0,helpers,partials,data) {
  var stack1, buffer = '';
  data.buffer.push("                <tr>\r\n                    <td>Title: ");
  stack1 = helpers._triageMustache.call(depth0, "title", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("</td>\r\n                    <td>Machine count: ");
  stack1 = helpers._triageMustache.call(depth0, "machine_count", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("</td>\r\n                </tr>\r\n");
  return buffer;
},"8":function(depth0,helpers,partials,data) {
  var stack1, buffer = '';
  data.buffer.push("                    <tr>\r\n                        <td>");
  stack1 = helpers._triageMustache.call(depth0, "time", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push(": ");
  stack1 = helpers._triageMustache.call(depth0, "title", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push(" plan ");
  stack1 = helpers._triageMustache.call(depth0, "planAction", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("</td>\r\n                        <td>\r\n");
  stack1 = helpers['if'].call(depth0, "promo_code", {"name":"if","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(9, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("                        </td>\r\n                   </tr>\r\n");
  return buffer;
},"9":function(depth0,helpers,partials,data) {
  var stack1, helperMissing=helpers.helperMissing, buffer = '';
  data.buffer.push("                                Promo:\r\n");
  stack1 = ((helpers['link-to'] || (depth0 && depth0['link-to']) || helperMissing).call(depth0, "promo", "promo_code", {"name":"link-to","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(10, data),"inverse":this.noop,"types":["STRING","ID"],"contexts":[depth0,depth0],"data":data}));
  if (stack1 != null) { data.buffer.push(stack1); }
  return buffer;
},"10":function(depth0,helpers,partials,data) {
  var stack1, buffer = '';
  data.buffer.push("                                    ");
  stack1 = helpers._triageMustache.call(depth0, "promo_code", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("\r\n");
  return buffer;
},"compiler":[6,">= 2.0.0-beta.1"],"main":function(depth0,helpers,partials,data) {
  var stack1, escapeExpression=this.escapeExpression, buffer = '';
  data.buffer.push("<div id=\"user-page\" data-role=\"page\" class=\"ui-page-active\">\r\n\r\n    <div data-role=\"header\" data-theme=\"b\">\r\n\r\n        <a class=\"ui-btn ui-btn-icon-left ui-icon-carat-l ui-corner-all responsive-button\"\r\n            href=\"#/users\">Users</a>\r\n\r\n        <h1>");
  stack1 = helpers._triageMustache.call(depth0, "view.user.email", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("</h1>\r\n\r\n        <a class=\"ui-btn ui-btn-icon-right ui-icon-eye ui-corner-all ui-state-disabled responsive-button\"\r\n            ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "suClicked", {"name":"action","hash":{
    'target': ("view")
  },"hashTypes":{'target': "STRING"},"hashContexts":{'target': depth0},"types":["STRING"],"contexts":[depth0],"data":data})));
  data.buffer.push("># su</a>\r\n\r\n    </div>\r\n\r\n    <div role=\"main\" class=\"ui-content\">\r\n\r\n        <!--\r\n            User loading\r\n        -->\r\n\r\n");
  stack1 = helpers.unless.call(depth0, "view.user.email", {"name":"unless","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(1, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("\r\n        <!--\r\n            Basic Info Collapsbile\r\n        -->\r\n\r\n        <div data-role=\"collapsible\" data-collapsed=\"false\">\r\n\r\n            <h4>Basic Info</h4>\r\n\r\n            <table class=\"info-table\">\r\n                <tr>\r\n                    <td>Activation Date</td>\r\n                    <td>");
  stack1 = helpers._triageMustache.call(depth0, "view.user.activationDate", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("</td>\r\n                </tr>\r\n                <tr>\r\n                    <td>Current plan</td>\r\n                    <td>");
  stack1 = helpers._triageMustache.call(depth0, "view.user.plan.title", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("\r\n");
  stack1 = helpers['if'].call(depth0, "view.user.plan.promo_code", {"name":"if","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(4, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("                    </td>\r\n                </tr>\r\n                <tr>\r\n                    <td>Keypair count</td>\r\n                    <td>");
  stack1 = helpers._triageMustache.call(depth0, "view.user.keypairs", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("</td>\r\n                </tr>\r\n                <tr>\r\n                    <td>Last login</td>\r\n                    <td>");
  stack1 = helpers._triageMustache.call(depth0, "view.user.lastLoginDate", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("</td>\r\n                </tr>\r\n                <tr>\r\n                    <td>Registration Date</td>\r\n                    <td>");
  stack1 = helpers._triageMustache.call(depth0, "view.user.registrationDate", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("</td>\r\n                </tr>\r\n                <tr>\r\n                    <td>Role</td>\r\n                    <td>");
  stack1 = helpers._triageMustache.call(depth0, "view.user.role", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("</td>\r\n                </tr>\r\n                <tr>\r\n                    <td>Status</td>\r\n                    <td>");
  stack1 = helpers._triageMustache.call(depth0, "view.user.status", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("</td>\r\n                </tr>\r\n            </table>\r\n\r\n        </div>\r\n\r\n        <!--\r\n            Backends Collapsible\r\n        -->\r\n\r\n        <div data-role=\"collapsible\">\r\n\r\n            <h4>Backends (");
  stack1 = helpers._triageMustache.call(depth0, "view.user.backends.length", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push(")</h4>\r\n\r\n            <table class=\"info-table\">\r\n");
  stack1 = helpers.each.call(depth0, "view.user.backends", {"name":"each","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(6, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("                <tr><td></td><td></td></tr> <!-- Decorative row -->\r\n                <tr>\r\n                    <td>Total Machines</td>\r\n                    <td>");
  stack1 = helpers._triageMustache.call(depth0, "view.user.total_machine_count", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("</td>\r\n                </tr>\r\n            </table>\r\n\r\n        </div>\r\n\r\n        <!--\r\n            Feedback Collapsible\r\n        -->\r\n\r\n        <div data-role=\"collapsible\">\r\n\r\n            <h4>Feedback</h4>\r\n\r\n            <table class=\"info-table\">\r\n                <tr>\r\n                    <td>First Name</td>\r\n                    <td>");
  stack1 = helpers._triageMustache.call(depth0, "view.user.first_name", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("</td>\r\n                </tr>\r\n                <tr>\r\n                    <td>Last Name</td>\r\n                    <td>");
  stack1 = helpers._triageMustache.call(depth0, "view.user.last_name", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("</td>\r\n                </tr>\r\n                <tr>\r\n                    <td>Company Name</td>\r\n                    <td>");
  stack1 = helpers._triageMustache.call(depth0, "view.user.feedback.company_name", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push(" </td>\r\n                </tr>\r\n                <tr>\r\n                    <td>Country</td>\r\n                    <td>");
  stack1 = helpers._triageMustache.call(depth0, "view.user.feedback.country", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("</td>\r\n                </tr>\r\n                <tr>\r\n                    <td>Number of Servers</td>\r\n                    <td>");
  stack1 = helpers._triageMustache.call(depth0, "view.user.feedback.number_of_servers", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("</td>\r\n                </tr>\r\n                <tr>\r\n                    <td>Number of People</td>\r\n                    <td>");
  stack1 = helpers._triageMustache.call(depth0, "view.user.feedback.number_of_people", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("</td>\r\n                </tr>\r\n                <tr>\r\n                    <td>Hosted Backends</td>\r\n                    <td>");
  stack1 = helpers._triageMustache.call(depth0, "view.user.feedback.hosted", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("</td>\r\n                </tr>\r\n                <tr>\r\n                    <td>Discovered mist.io from</td>\r\n                    <td>");
  stack1 = helpers._triageMustache.call(depth0, "view.user.feedback.discover", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("</td>\r\n                </tr>\r\n                <tr>\r\n                    <td>Satisified from mist.io</td>\r\n                    <td>");
  stack1 = helpers._triageMustache.call(depth0, "view.user.feedback.satisfied", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("</td>\r\n                </tr>\r\n                <tr>\r\n                    <td>Considered using similar service</td>\r\n                    <td>");
  stack1 = helpers._triageMustache.call(depth0, "view.user.feedback.alternatives", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("</td>\r\n                </tr>\r\n                <tr>\r\n                    <td>How can we improve mist.io?</td>\r\n                    <td>");
  stack1 = helpers._triageMustache.call(depth0, "view.user.feedback.improve", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("</td>\r\n                </tr>\r\n                <tr>\r\n                    <td>Can we follow up?</td>\r\n                    <td>");
  stack1 = helpers._triageMustache.call(depth0, "view.user.feedback.follow_up", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("</td>\r\n                </tr>\r\n            </table>\r\n\r\n        </div>\r\n\r\n        <!--\r\n            Subsription History Collapsbile\r\n        -->\r\n\r\n        <div data-role=\"collapsible\">\r\n\r\n            <h4>Subscription History</h4>\r\n\r\n            <table class=\"info-table\">\r\n");
  stack1 = helpers.each.call(depth0, "view.user.plans", {"name":"each","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(8, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("            </table>\r\n\r\n        </div>\r\n\r\n        <div class=\"mid-padding\"></div>\r\n\r\n    </div>\r\n\r\n    ");
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "Mist.userActionsView", {"name":"view","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("\r\n\r\n    ");
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "Mist.confirmationView", {"name":"view","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("\r\n\r\n    <div class=\"ui-grid-b\" data-role=\"footer\" data-theme=\"b\">\r\n\r\n        <div class=\"ui-block-a\">\r\n            <a class=\"ui-btn ui-corner-all ui-btn-icon-left ui-icon-delete\"\r\n                ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "deleteClicked", {"name":"action","hash":{
    'target': ("view")
  },"hashTypes":{'target': "STRING"},"hashContexts":{'target': depth0},"types":["STRING"],"contexts":[depth0],"data":data})));
  data.buffer.push(">Delete</a>\r\n        </div>\r\n\r\n        <div class=\"ui-block-b\">\r\n            <a class=\"ui-btn ui-corner-all ui-btn-icon-left ui-icon-bullets\"\r\n                ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "logsClicked", {"name":"action","hash":{
    'target': ("view")
  },"hashTypes":{'target': "STRING"},"hashContexts":{'target': depth0},"types":["STRING"],"contexts":[depth0],"data":data})));
  data.buffer.push(">Logs</a>\r\n        </div>\r\n\r\n        <div class=\"ui-block-c\">\r\n            <a id=\"user-actions-btn\" class=\"ui-btn ui-corner-all ui-btn-icon-left ui-icon-gear\"\r\n                ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "actionsClicked", {"name":"action","hash":{
    'target': ("view")
  },"hashTypes":{'target': "STRING"},"hashContexts":{'target': depth0},"types":["STRING"],"contexts":[depth0],"data":data})));
  data.buffer.push(">Actions</a>\r\n        </div>\r\n    </div>\r\n</div>\r\n");
  return buffer;
},"useData":true});

Ember.TEMPLATES["user_actions"] = Ember.HTMLBars.template({"1":function(depth0,helpers,partials,data) {
  var stack1, escapeExpression=this.escapeExpression, buffer = '';
  data.buffer.push("                <li data-icon=\"false\">\n                    <a class=\"ui-btn ui-mini\"\n                    ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "promoClicked", "title", {"name":"action","hash":{
    'target': ("view")
  },"hashTypes":{'target': "STRING"},"hashContexts":{'target': depth0},"types":["STRING","ID"],"contexts":[depth0,depth0],"data":data})));
  data.buffer.push(">");
  stack1 = helpers._triageMustache.call(depth0, "title", {"name":"_triageMustache","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("</a>\n                </li>\n");
  return buffer;
},"3":function(depth0,helpers,partials,data) {
  var escapeExpression=this.escapeExpression, buffer = '';
  data.buffer.push("\n                <a class=\"ui-btn ui-mini ui-btn-corner-all\"\n                    ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "assignEnterpriseClicked", {"name":"action","hash":{
    'target': ("view")
  },"hashTypes":{'target': "STRING"},"hashContexts":{'target': depth0},"types":["STRING"],"contexts":[depth0],"data":data})));
  data.buffer.push(">\n                    Assign Enterprise Plan\n                </a>\n\n                <div id=\"enterprise-plan-bundle\" class=\"inline-form\">\n                    <label>Price in dollars:</label>\n                    ");
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "Mist.TextField", {"name":"view","hash":{
    'valueBinding': ("Mist.userActionsController.enterprisePrice")
  },"hashTypes":{'valueBinding': "STRING"},"hashContexts":{'valueBinding': depth0},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("\n                    <label>Machine limit:</label>\n                    ");
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "Mist.TextField", {"name":"view","hash":{
    'valueBinding': ("Mist.userActionsController.enterpriseMachinesLimit")
  },"hashTypes":{'valueBinding': "STRING"},"hashContexts":{'valueBinding': depth0},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("\n                    <a class=\"ui-btn ui-btn-b ui-mini ui-btn-corner-all\"\n                        ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "assignEnterpriseOkClicked", {"name":"action","hash":{
    'target': ("view")
  },"hashTypes":{'target': "STRING"},"hashContexts":{'target': depth0},"types":["STRING"],"contexts":[depth0],"data":data})));
  data.buffer.push(">OK</a>\n                </div>\n\n");
  return buffer;
},"5":function(depth0,helpers,partials,data) {
  var escapeExpression=this.escapeExpression, buffer = '';
  data.buffer.push("\n                <a class=\"ui-btn ui-mini ui-btn-corner-all\"\n                    ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "removeEnterpriseClicked", {"name":"action","hash":{
    'target': ("view")
  },"hashTypes":{'target': "STRING"},"hashContexts":{'target': depth0},"types":["STRING"],"contexts":[depth0],"data":data})));
  data.buffer.push(">\n                    Remove Enterprise Plan\n                </a>\n\n");
  return buffer;
},"compiler":[6,">= 2.0.0-beta.1"],"main":function(depth0,helpers,partials,data) {
  var stack1, escapeExpression=this.escapeExpression, buffer = '';
  data.buffer.push("<div id=\"user-actions-screen\" class=\"ui-popup-screen ui-screen-hidden ui-overlay-b\"></div>\n<div id=\"user-actions-popup\"\n     class=\"ui-popup-container ui-popup-hidden ui-body-inherit ui-overlay-shadow ui-corner-all\">\n\n    <div id=\"user-actions\"\n         class=\"ui-popup mid-popup\"\n         data-role=\"popup\"\n         data-enhanced=\"true\"\n         data-transition=\"slideup\"\n         data-position-to=\"#user-actions-btn\">\n\n        <div data-role=\"header\" data-theme=\"b\">\n            <h1>Actions</h1>\n        </div>\n\n        <div role=\"main\" class=\"ui-content\" data-theme=\"a\">\n\n            <!--\n                PROMO ASSIGNMENT\n            -->\n\n            <a class=\"ui-btn ui-mini ui-btn-corner-all\" ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "assignPromoClicked", {"name":"action","hash":{
    'target': ("view")
  },"hashTypes":{'target': "STRING"},"hashContexts":{'target': depth0},"types":["STRING"],"contexts":[depth0],"data":data})));
  data.buffer.push(">Assign promo</a>\n\n            <ul id=\"select-promo-code\" class=\"inline-form\" data-role=\"listview\" data-inset=\"true\">\n");
  stack1 = helpers.each.call(depth0, "Mist.promosController.model", {"name":"each","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(1, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("            </ul>\n\n\n            <!--\n                ENTERPRISE ASSIGNMENT\n            -->\n\n");
  stack1 = helpers.unless.call(depth0, "Mist.userActionsController.hasEnterprise", {"name":"unless","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(3, data),"inverse":this.program(5, data),"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("\n            <!--\n                PLAN EXTENTION\n            -->\n\n            <a class=\"ui-btn ui-mini ui-btn-corner-all\"\n                ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "extendPlanClicked", {"name":"action","hash":{
    'target': ("view")
  },"hashTypes":{'target': "STRING"},"hashContexts":{'target': depth0},"types":["STRING"],"contexts":[depth0],"data":data})));
  data.buffer.push(">Extend Plan</a>\n\n            <div id=\"extend-plan-bundle\" class=\"inline-form\">\n                <label>Additional days:</label>\n                ");
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "Mist.TextField", {"name":"view","hash":{
    'valueBinding': ("Mist.userActionsController.additionalDays")
  },"hashTypes":{'valueBinding': "STRING"},"hashContexts":{'valueBinding': depth0},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("\n                <a class=\"ui-btn ui-btn-b ui-mini ui-btn-corner-all\"\n                    ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "extendPlanOkClicked", {"name":"action","hash":{
    'target': ("view")
  },"hashTypes":{'target': "STRING"},"hashContexts":{'target': depth0},"types":["STRING"],"contexts":[depth0],"data":data})));
  data.buffer.push(">OK</a>\n            </div>\n\n            <!--\n                OTHER STUFF\n            -->\n\n            <a class=\"ui-btn ui-mini ui-btn-corner-all\" ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "grantAdminClicked", {"name":"action","hash":{
    'target': ("view")
  },"hashTypes":{'target': "STRING"},"hashContexts":{'target': depth0},"types":["STRING"],"contexts":[depth0],"data":data})));
  data.buffer.push(">Grant admin</a>\n            <a class=\"ui-btn ui-mini ui-btn-corner-all\" ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "removeAdminClicked", {"name":"action","hash":{
    'target': ("view")
  },"hashTypes":{'target': "STRING"},"hashContexts":{'target': depth0},"types":["STRING"],"contexts":[depth0],"data":data})));
  data.buffer.push(">Revoke admin</a>\n            <a class=\"ui-btn ui-mini ui-btn-corner-all\" ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "makePendingClicked", {"name":"action","hash":{
    'target': ("view")
  },"hashTypes":{'target': "STRING"},"hashContexts":{'target': depth0},"types":["STRING"],"contexts":[depth0],"data":data})));
  data.buffer.push(">Make pending</a>\n            <a class=\"ui-btn ui-mini ui-btn-corner-all\" ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "makeConfirmedClicked", {"name":"action","hash":{
    'target': ("view")
  },"hashTypes":{'target': "STRING"},"hashContexts":{'target': depth0},"types":["STRING"],"contexts":[depth0],"data":data})));
  data.buffer.push(">Make confirmed</a>\n            <a class=\"ui-btn ui-mini ui-btn-corner-all\" ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "backClicked", {"name":"action","hash":{
    'target': ("view")
  },"hashTypes":{'target': "STRING"},"hashContexts":{'target': depth0},"types":["STRING"],"contexts":[depth0],"data":data})));
  data.buffer.push(">Back</a>\n\n        </div>\n    </div>\n</div>\n");
  return buffer;
},"useData":true});

Ember.TEMPLATES["user_list"] = Ember.HTMLBars.template({"1":function(depth0,helpers,partials,data) {
  data.buffer.push("            <div class=\"ajax-loader\"></div>\n");
  },"3":function(depth0,helpers,partials,data) {
  var escapeExpression=this.escapeExpression, buffer = '';
  data.buffer.push("                ");
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "Mist.userListItemView", {"name":"view","hash":{
    'class': ("checkbox-link"),
    'userBinding': ("this")
  },"hashTypes":{'class': "STRING",'userBinding': "STRING"},"hashContexts":{'class': depth0,'userBinding': depth0},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("\n");
  return buffer;
},"compiler":[6,">= 2.0.0-beta.1"],"main":function(depth0,helpers,partials,data) {
  var stack1, escapeExpression=this.escapeExpression, buffer = '';
  data.buffer.push("<div id=\"user-list-page\" data-role=\"page\" class=\"ui-page-active\">\n\n    <div data-role=\"header\" data-theme=\"b\">\n\n        <a class=\"responsive-button\" data-icon=\"home\" href=\"#\">Home</a>\n\n        <h1>Users</h1>\n\n    </div>\n\n\n    <div role=\"main\" class=\"ui-content\" data-theme=\"c\">\n\n");
  stack1 = helpers['if'].call(depth0, "Mist.usersController.loading", {"name":"if","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(1, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("\n        ");
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "Mist.TextField", {"name":"view","hash":{
    'id': ("search-term-input"),
    'placeholder': ("Search users ..."),
    'name': ("search-term-input"),
    'valueBinding': ("Mist.userSearchController.searchTerm")
  },"hashTypes":{'id': "STRING",'placeholder': "STRING",'name': "STRING",'valueBinding': "STRING"},"hashContexts":{'id': depth0,'placeholder': depth0,'name': depth0,'valueBinding': depth0},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("\n\n");
  stack1 = helpers['if'].call(depth0, "Mist.userSearchController.isSearching", {"name":"if","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(1, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("\n        <ul data-role=\"listview\"\n            data-inset=\"true\"\n            class=\"checkbox-list\">\n");
  stack1 = helpers.each.call(depth0, "view.renderedUsers", {"name":"each","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(3, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("        </ul>\n\n");
  stack1 = helpers['if'].call(depth0, "view.renderingMoreUsers", {"name":"if","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(1, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("\n        <div class=\"mid-padding\"></div>\n\n    </div>\n\n    ");
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "Mist.confirmationView", {"name":"view","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("\n\n    ");
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "Mist.userActionsView", {"name":"view","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("\n\n    <div class=\"ui-grid-a\" data-role=\"footer\" data-theme=\"b\">\n\n        <div class=\"ui-block-a\">\n            <a class=\"ui-btn ui-corner-all ui-btn-icon-left ui-icon-delete\"\n                ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "deleteClicked", {"name":"action","hash":{
    'target': ("view")
  },"hashTypes":{'target': "STRING"},"hashContexts":{'target': depth0},"types":["STRING"],"contexts":[depth0],"data":data})));
  data.buffer.push(">Delete</a>\n        </div>\n\n        <div class=\"ui-block-b\">\n            <a id=\"user-actions-btn\" class=\"ui-btn ui-corner-all ui-btn-icon-left ui-icon-gear\"\n                ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "actionsClicked", {"name":"action","hash":{
    'target': ("view")
  },"hashTypes":{'target': "STRING"},"hashContexts":{'target': depth0},"types":["STRING"],"contexts":[depth0],"data":data})));
  data.buffer.push(">Actions</a>\n        </div>\n    </div>\n\n</div>\n");
  return buffer;
},"useData":true});

Ember.TEMPLATES["user_list_item"] = Ember.HTMLBars.template({"1":function(depth0,helpers,partials,data) {
  var stack1, escapeExpression=this.escapeExpression, buffer = '';
  data.buffer.push("\r\n    <div class=\"ui-grid-a\">\r\n        <div class=\"ui-block-a user-name\">");
  data.buffer.push(escapeExpression(helpers.unbound.call(depth0, "view.user.email", {"name":"unbound","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("</div>\r\n        <div class=\"ui-block-b\">\r\n");
  stack1 = helpers['if'].call(depth0, "view.user.role", {"name":"if","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(2, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  stack1 = helpers['if'].call(depth0, "view.user.plan.title", {"name":"if","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(4, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  stack1 = helpers['if'].call(depth0, "status", {"name":"if","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(6, data),"inverse":this.noop,"types":["ID"],"contexts":[depth0],"data":data});
  if (stack1 != null) { data.buffer.push(stack1); }
  data.buffer.push("        </div>\r\n    </div>\r\n\r\n");
  return buffer;
},"2":function(depth0,helpers,partials,data) {
  var escapeExpression=this.escapeExpression, buffer = '';
  data.buffer.push("                <span>");
  data.buffer.push(escapeExpression(helpers.unbound.call(depth0, "view.user.role", {"name":"unbound","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("</span>\r\n");
  return buffer;
},"4":function(depth0,helpers,partials,data) {
  var escapeExpression=this.escapeExpression, buffer = '';
  data.buffer.push("                <span>");
  data.buffer.push(escapeExpression(helpers.unbound.call(depth0, "view.user.plan.title", {"name":"unbound","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("</span>\r\n");
  return buffer;
},"6":function(depth0,helpers,partials,data) {
  var escapeExpression=this.escapeExpression, buffer = '';
  data.buffer.push("                <span>");
  data.buffer.push(escapeExpression(helpers.unbound.call(depth0, "status", {"name":"unbound","hash":{},"hashTypes":{},"hashContexts":{},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("</span>\r\n");
  return buffer;
},"compiler":[6,">= 2.0.0-beta.1"],"main":function(depth0,helpers,partials,data) {
  var stack1, escapeExpression=this.escapeExpression, helperMissing=helpers.helperMissing, buffer = '';
  data.buffer.push("<label>");
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "Mist.Checkbox", {"name":"view","hash":{
    'checkedBinding': ("view.user.selected")
  },"hashTypes":{'checkedBinding': "STRING"},"hashContexts":{'checkedBinding': depth0},"types":["ID"],"contexts":[depth0],"data":data})));
  data.buffer.push("</label>\r\n\r\n");
  stack1 = ((helpers['link-to'] || (depth0 && depth0['link-to']) || helperMissing).call(depth0, "user", "view.user", {"name":"link-to","hash":{},"hashTypes":{},"hashContexts":{},"fn":this.program(1, data),"inverse":this.noop,"types":["STRING","ID"],"contexts":[depth0,depth0],"data":data}));
  if (stack1 != null) { data.buffer.push(stack1); }
  return buffer;
},"useData":true});

Ember.TEMPLATES["users"] = Ember.HTMLBars.template({"compiler":[6,">= 2.0.0-beta.1"],"main":function(depth0,helpers,partials,data) {
  var escapeExpression=this.escapeExpression, buffer = '';
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "users", {"name":"view","hash":{},"hashTypes":{},"hashContexts":{},"types":["STRING"],"contexts":[depth0],"data":data})));
  data.buffer.push("\n");
  return buffer;
},"useData":true});    callback();
      }
    });
