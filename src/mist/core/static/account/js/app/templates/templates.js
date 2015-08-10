define('app/templates/templates', ['ember'], function() {
  return function (callback) {
    if (!JS_BUILD) {
      require([
        'text!app/templates/countries.hbs',
        'text!app/templates/feedback.hbs',
        'text!app/templates/home.hbs',
        'text!app/templates/messagebox.hbs',
        'text!app/templates/plan.hbs',
        'text!app/templates/user_menu.hbs',
      ], function () {
        Ember.TEMPLATES['countries'] = Ember.Handlebars.compile(arguments[0]);
        Ember.TEMPLATES['feedback'] = Ember.Handlebars.compile(arguments[1]);
        Ember.TEMPLATES['home'] = Ember.Handlebars.compile(arguments[2]);
        Ember.TEMPLATES['messagebox'] = Ember.Handlebars.compile(arguments[3]);
        Ember.TEMPLATES['plan'] = Ember.Handlebars.compile(arguments[4]);
        Ember.TEMPLATES['user_menu'] = Ember.Handlebars.compile(arguments[5]);
        callback();
      });
      return;
    }
Ember.TEMPLATES["countries"] = Ember.Handlebars.template(function anonymous(Handlebars,depth0,helpers,partials,data) {
this.compilerInfo = [4,'>= 1.0.0'];
helpers = this.merge(helpers, Ember.Handlebars.helpers); data = data || {};
  


  data.buffer.push("\n    <option value=\"\">-- Select --</option>\n    <option value=\"Afghanistan\">Afghanistan</option>\n    <option value=\"Albania\">Albania</option>\n    <option value=\"Algeria\">Algeria</option>\n    <option value=\"American Samoa\">American Samoa</option>\n    <option value=\"Andorra\">Andorra</option>\n    <option value=\"Angola\">Angola</option>\n    <option value=\"Anguilla\">Anguilla</option>\n    <option value=\"Antarctica\">Antarctica</option>\n    <option value=\"Antigua and Barbuda\">Antigua and Barbuda</option>\n    <option value=\"Argentina\">Argentina</option>\n    <option value=\"Armenia\">Armenia</option>\n    <option value=\"Aruba\">Aruba</option>\n    <option value=\"Australia\">Australia</option>\n    <option value=\"Austria\">Austria</option>\n    <option value=\"Azerbaijan\">Azerbaijan</option>\n    <option value=\"Bahamas\">Bahamas</option>\n    <option value=\"Bahrain\">Bahrain</option>\n    <option value=\"Bangladesh\">Bangladesh</option>\n    <option value=\"Barbados\">Barbados</option>\n    <option value=\"Belarus\">Belarus</option>\n    <option value=\"Belgium\">Belgium</option>\n    <option value=\"Belize\">Belize</option>\n    <option value=\"Benin\">Benin</option>\n    <option value=\"Bermuda\">Bermuda</option>\n    <option value=\"Bhutan\">Bhutan</option>\n    <option value=\"Bolivia\">Bolivia</option>\n    <option value=\"Bosnia and Herzegovina\">Bosnia and Herzegovina</option>\n    <option value=\"Botswana\">Botswana</option>\n    <option value=\"Bouvet Island\">Bouvet Island</option>\n    <option value=\"Brazil\">Brazil</option>\n    <option value=\"British Indian Ocean Territory\">British Indian Ocean Territory</option>\n    <option value=\"Brunei Darussalam\">Brunei Darussalam</option>\n    <option value=\"Bulgaria\">Bulgaria</option>\n    <option value=\"Burkina Faso\">Burkina Faso</option>\n    <option value=\"Burundi\">Burundi</option>\n    <option value=\"Cambodia\">Cambodia</option>\n    <option value=\"Cameroon\">Cameroon</option>\n    <option value=\"Canada\">Canada</option>\n    <option value=\"Cape Verde\">Cape Verde</option>\n    <option value=\"Cayman Islands\">Cayman Islands</option>\n    <option value=\"Central African Republic\">Central African Republic</option>\n    <option value=\"Chad\">Chad</option>\n    <option value=\"Chile\">Chile</option>\n    <option value=\"China\">China</option>\n    <option value=\"Christmas Island\">Christmas Island</option>\n    <option value=\"Cocos (Keeling) Islands\">Cocos (Keeling) Islands</option>\n    <option value=\"Colombia\">Colombia</option>\n    <option value=\"Comoros\">Comoros</option>\n    <option value=\"Congo\">Congo</option>\n    <option value=\"Congo, The Democratic Republic of The\">Congo, The Democratic Republic of The</option>\n    <option value=\"Cook Islands\">Cook Islands</option>\n    <option value=\"Costa Rica\">Costa Rica</option>\n    <option value=\"Cote D'ivoire\">Cote D'ivoire</option>\n    <option value=\"Croatia\">Croatia</option>\n    <option value=\"Cuba\">Cuba</option>\n    <option value=\"Cyprus\">Cyprus</option>\n    <option value=\"Czech Republic\">Czech Republic</option>\n    <option value=\"Denmark\">Denmark</option>\n    <option value=\"Djibouti\">Djibouti</option>\n    <option value=\"Dominica\">Dominica</option>\n    <option value=\"Dominican Republic\">Dominican Republic</option>\n    <option value=\"Ecuador\">Ecuador</option>\n    <option value=\"Egypt\">Egypt</option>\n    <option value=\"El Salvador\">El Salvador</option>\n    <option value=\"Equatorial Guinea\">Equatorial Guinea</option>\n    <option value=\"Eritrea\">Eritrea</option>\n    <option value=\"Estonia\">Estonia</option>\n    <option value=\"Ethiopia\">Ethiopia</option>\n    <option value=\"Falkland Islands (Malvinas)\">Falkland Islands (Malvinas)</option>\n    <option value=\"Faroe Islands\">Faroe Islands</option>\n    <option value=\"Fiji\">Fiji</option>\n    <option value=\"Finland\">Finland</option>\n    <option value=\"France\">France</option>\n    <option value=\"French Guiana\">French Guiana</option>\n    <option value=\"French Polynesia\">French Polynesia</option>\n    <option value=\"French Southern Territories\">French Southern Territories</option>\n    <option value=\"Gabon\">Gabon</option>\n    <option value=\"Gambia\">Gambia</option>\n    <option value=\"Georgia\">Georgia</option>\n    <option value=\"Germany\">Germany</option>\n    <option value=\"Ghana\">Ghana</option>\n    <option value=\"Gibraltar\">Gibraltar</option>\n    <option value=\"Greece\">Greece</option>\n    <option value=\"Greenland\">Greenland</option>\n    <option value=\"Grenada\">Grenada</option>\n    <option value=\"Guadeloupe\">Guadeloupe</option>\n    <option value=\"Guam\">Guam</option>\n    <option value=\"Guatemala\">Guatemala</option>\n    <option value=\"Guernsey\">Guernsey</option>\n    <option value=\"Guinea\">Guinea</option>\n    <option value=\"Guinea-bissau\">Guinea-bissau</option>\n    <option value=\"Guyana\">Guyana</option>\n    <option value=\"Haiti\">Haiti</option>\n    <option value=\"Heard Island and Mcdonald Islands\">Heard Island and Mcdonald Islands</option>\n    <option value=\"Holy See (Vatican City State)\">Holy See (Vatican City State)</option>\n    <option value=\"Honduras\">Honduras</option>\n    <option value=\"Hong Kong\">Hong Kong</option>\n    <option value=\"Hungary\">Hungary</option>\n    <option value=\"Iceland\">Iceland</option>\n    <option value=\"India\">India</option>\n    <option value=\"Indonesia\">Indonesia</option>\n    <option value=\"Iran, Islamic Republic of\">Iran, Islamic Republic of</option>\n    <option value=\"Iraq\">Iraq</option>\n    <option value=\"Ireland\">Ireland</option>\n    <option value=\"Isle of Man\">Isle of Man</option>\n    <option value=\"Israel\">Israel</option>\n    <option value=\"Italy\">Italy</option>\n    <option value=\"Jamaica\">Jamaica</option>\n    <option value=\"Japan\">Japan</option>\n    <option value=\"Jersey\">Jersey</option>\n    <option value=\"Jordan\">Jordan</option>\n    <option value=\"Kazakhstan\">Kazakhstan</option>\n    <option value=\"Kenya\">Kenya</option>\n    <option value=\"Kiribati\">Kiribati</option>\n    <option value=\"Korea, Democratic People's Republic of\">Korea, Democratic People's Republic of</option>\n    <option value=\"Korea, Republic of\">Korea, Republic of</option>\n    <option value=\"Kuwait\">Kuwait</option>\n    <option value=\"Kyrgyzstan\">Kyrgyzstan</option>\n    <option value=\"Lao People's Democratic Republic\">Lao People's Democratic Republic</option>\n    <option value=\"Latvia\">Latvia</option>\n    <option value=\"Lebanon\">Lebanon</option>\n    <option value=\"Lesotho\">Lesotho</option>\n    <option value=\"Liberia\">Liberia</option>\n    <option value=\"Libyan Arab Jamahiriya\">Libyan Arab Jamahiriya</option>\n    <option value=\"Liechtenstein\">Liechtenstein</option>\n    <option value=\"Lithuania\">Lithuania</option>\n    <option value=\"Luxembourg\">Luxembourg</option>\n    <option value=\"Macao\">Macao</option>\n    <option value=\"Macedonia, The Former Yugoslav Republic of\">Macedonia, The Former Yugoslav Republic of</option>\n    <option value=\"Madagascar\">Madagascar</option>\n    <option value=\"Malawi\">Malawi</option>\n    <option value=\"Malaysia\">Malaysia</option>\n    <option value=\"Maldives\">Maldives</option>\n    <option value=\"Mali\">Mali</option>\n    <option value=\"Malta\">Malta</option>\n    <option value=\"Marshall Islands\">Marshall Islands</option>\n    <option value=\"Martinique\">Martinique</option>\n    <option value=\"Mauritania\">Mauritania</option>\n    <option value=\"Mauritius\">Mauritius</option>\n    <option value=\"Mayotte\">Mayotte</option>\n    <option value=\"Mexico\">Mexico</option>\n    <option value=\"Micronesia, Federated States of\">Micronesia, Federated States of</option>\n    <option value=\"Moldova, Republic of\">Moldova, Republic of</option>\n    <option value=\"Monaco\">Monaco</option>\n    <option value=\"Mongolia\">Mongolia</option>\n    <option value=\"Montenegro\">Montenegro</option>\n    <option value=\"Montserrat\">Montserrat</option>\n    <option value=\"Morocco\">Morocco</option>\n    <option value=\"Mozambique\">Mozambique</option>\n    <option value=\"Myanmar\">Myanmar</option>\n    <option value=\"Namibia\">Namibia</option>\n    <option value=\"Nauru\">Nauru</option>\n    <option value=\"Nepal\">Nepal</option>\n    <option value=\"Netherlands\">Netherlands</option>\n    <option value=\"Netherlands Antilles\">Netherlands Antilles</option>\n    <option value=\"New Caledonia\">New Caledonia</option>\n    <option value=\"New Zealand\">New Zealand</option>\n    <option value=\"Nicaragua\">Nicaragua</option>\n    <option value=\"Niger\">Niger</option>\n    <option value=\"Nigeria\">Nigeria</option>\n    <option value=\"Niue\">Niue</option>\n    <option value=\"Norfolk Island\">Norfolk Island</option>\n    <option value=\"Northern Mariana Islands\">Northern Mariana Islands</option>\n    <option value=\"Norway\">Norway</option>\n    <option value=\"Oman\">Oman</option>\n    <option value=\"Pakistan\">Pakistan</option>\n    <option value=\"Palau\">Palau</option>\n    <option value=\"Palestinian Territory, Occupied\">Palestinian Territory, Occupied</option>\n    <option value=\"Panama\">Panama</option>\n    <option value=\"Papua New Guinea\">Papua New Guinea</option>\n    <option value=\"Paraguay\">Paraguay</option>\n    <option value=\"Peru\">Peru</option>\n    <option value=\"Philippines\">Philippines</option>\n    <option value=\"Pitcairn\">Pitcairn</option>\n    <option value=\"Poland\">Poland</option>\n    <option value=\"Portugal\">Portugal</option>\n    <option value=\"Puerto Rico\">Puerto Rico</option>\n    <option value=\"Qatar\">Qatar</option>\n    <option value=\"Reunion\">Reunion</option>\n    <option value=\"Romania\">Romania</option>\n    <option value=\"Russian Federation\">Russian Federation</option>\n    <option value=\"Rwanda\">Rwanda</option>\n    <option value=\"Saint Helena\">Saint Helena</option>\n    <option value=\"Saint Kitts and Nevis\">Saint Kitts and Nevis</option>\n    <option value=\"Saint Lucia\">Saint Lucia</option>\n    <option value=\"Saint Pierre and Miquelon\">Saint Pierre and Miquelon</option>\n    <option value=\"Saint Vincent and The Grenadines\">Saint Vincent and The Grenadines</option>\n    <option value=\"Samoa\">Samoa</option>\n    <option value=\"San Marino\">San Marino</option>\n    <option value=\"Sao Tome and Principe\">Sao Tome and Principe</option>\n    <option value=\"Saudi Arabia\">Saudi Arabia</option>\n    <option value=\"Senegal\">Senegal</option>\n    <option value=\"Serbia\">Serbia</option>\n    <option value=\"Seychelles\">Seychelles</option>\n    <option value=\"Sierra Leone\">Sierra Leone</option>\n    <option value=\"Singapore\">Singapore</option>\n    <option value=\"Slovakia\">Slovakia</option>\n    <option value=\"Slovenia\">Slovenia</option>\n    <option value=\"Solomon Islands\">Solomon Islands</option>\n    <option value=\"Somalia\">Somalia</option>\n    <option value=\"South Africa\">South Africa</option>\n    <option value=\"South Georgia and The South Sandwich Islands\">South Georgia and The South Sandwich Islands</option>\n    <option value=\"Spain\">Spain</option>\n    <option value=\"Sri Lanka\">Sri Lanka</option>\n    <option value=\"Sudan\">Sudan</option>\n    <option value=\"Suriname\">Suriname</option>\n    <option value=\"Svalbard and Jan Mayen\">Svalbard and Jan Mayen</option>\n    <option value=\"Swaziland\">Swaziland</option>\n    <option value=\"Sweden\">Sweden</option>\n    <option value=\"Switzerland\">Switzerland</option>\n    <option value=\"Syrian Arab Republic\">Syrian Arab Republic</option>\n    <option value=\"Taiwan, Province of China\">Taiwan, Province of China</option>\n    <option value=\"Tajikistan\">Tajikistan</option>\n    <option value=\"Tanzania, United Republic of\">Tanzania, United Republic of</option>\n    <option value=\"Thailand\">Thailand</option>\n    <option value=\"Timor-leste\">Timor-leste</option>\n    <option value=\"Togo\">Togo</option>\n    <option value=\"Tokelau\">Tokelau</option>\n    <option value=\"Tonga\">Tonga</option>\n    <option value=\"Trinidad and Tobago\">Trinidad and Tobago</option>\n    <option value=\"Tunisia\">Tunisia</option>\n    <option value=\"Turkey\">Turkey</option>\n    <option value=\"Turkmenistan\">Turkmenistan</option>\n    <option value=\"Turks and Caicos Islands\">Turks and Caicos Islands</option>\n    <option value=\"Tuvalu\">Tuvalu</option>\n    <option value=\"Uganda\">Uganda</option>\n    <option value=\"Ukraine\">Ukraine</option>\n    <option value=\"United Arab Emirates\">United Arab Emirates</option>\n    <option value=\"United Kingdom\">United Kingdom</option>\n    <option value=\"United States\">United States</option>\n    <option value=\"United States Minor Outlying Islands\">United States Minor Outlying Islands</option>\n    <option value=\"Uruguay\">Uruguay</option>\n    <option value=\"Uzbekistan\">Uzbekistan</option>\n    <option value=\"Vanuatu\">Vanuatu</option>\n    <option value=\"Venezuela\">Venezuela</option>\n    <option value=\"Viet Nam\">Viet Nam</option>\n    <option value=\"Virgin Islands, British\">Virgin Islands, British</option>\n    <option value=\"Virgin Islands, U.S.\">Virgin Islands, U.S.</option>\n    <option value=\"Wallis and Futuna\">Wallis and Futuna</option>\n    <option value=\"Western Sahara\">Western Sahara</option>\n    <option value=\"Yemen\">Yemen</option>\n    <option value=\"Zambia\">Zambia</option>\n    <option value=\"Zimbabwe\">Zimbabwe</option>\n");
  
});
Ember.TEMPLATES["feedback"] = Ember.Handlebars.template(function anonymous(Handlebars,depth0,helpers,partials,data) {
this.compilerInfo = [4,'>= 1.0.0'];
helpers = this.merge(helpers, Ember.Handlebars.helpers); data = data || {};
  var buffer = '', helper, options, helperMissing=helpers.helperMissing, escapeExpression=this.escapeExpression;


  data.buffer.push("    <div data-role=\"header\">\n        <h1>Feedback <span id=\"page-no\">(Page 1 of 2)</span></h1>\n    </div>\n    <div data-role=\"content\" data-theme=\"c\">\n        <div class=\"details-container\">\n            <div id=\"page-one\">\n                <div class=\"field-legend\">What's your first name? </div>\n                <div class=\"field-input\">\n                    <input type=\"text\" id=\"details-user-first-name\" ");
  data.buffer.push(escapeExpression((helper = helpers.bindAttr || (depth0 && depth0.bindAttr),options={hash:{
    'value': ("view.firstName")
  },hashTypes:{'value': "STRING"},hashContexts:{'value': depth0},contexts:[],types:[],data:data},helper ? helper.call(depth0, options) : helperMissing.call(depth0, "bindAttr", options))));
  data.buffer.push("  />\n                </div>\n                <div class=\"details-required\" id=\"details-first-name-required\">*required</div>\n                \n                <div class=\"field-legend\">What's your last name? </div>\n                <div class=\"field-input\">\n                    <input type=\"text\" id=\"details-user-last-name\" ");
  data.buffer.push(escapeExpression((helper = helpers.bindAttr || (depth0 && depth0.bindAttr),options={hash:{
    'value': ("view.lastName")
  },hashTypes:{'value': "STRING"},hashContexts:{'value': depth0},contexts:[],types:[],data:data},helper ? helper.call(depth0, options) : helperMissing.call(depth0, "bindAttr", options))));
  data.buffer.push("  />\n                </div>\n                <div class=\"details-required\" id=\"details-last-name-required\">*required</div>\n                <div class=\"field-legend\">What's your company name? </div>\n                <div class=\"field-input\">\n                    <input type=\"text\" id=\"details-company-name\" ");
  data.buffer.push(escapeExpression((helper = helpers.bindAttr || (depth0 && depth0.bindAttr),options={hash:{
    'value': ("view.company_name")
  },hashTypes:{'value': "STRING"},hashContexts:{'value': depth0},contexts:[],types:[],data:data},helper ? helper.call(depth0, options) : helperMissing.call(depth0, "bindAttr", options))));
  data.buffer.push(" />\n                </div>\n                <div class=\"details-required\" id=\"details-company-required\">*required</div>\n                <div class=\"field-legend\">Where is your business located: </div>\n                <div class=\"field-input\">\n                    <select id=\"details-country\" name=\"countries\">\n                        ");
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "Mist.CountriesView", {hash:{},hashTypes:{},hashContexts:{},contexts:[depth0],types:["ID"],data:data})));
  data.buffer.push("\n                    </select>\n                </div>\n                <div class=\"details-required\" id=\"details-country-required\">*required</div>\n                <div class=\"field-legend\">How many people work there? </div>\n                <div class=\"field-input\">\n                    <select id=\"details-number_of_people\">\n                        <option value=\"\">-- Select --</option>\n                        <option vale=\"1-5\">1-5</option>\n                        <option vale=\"6-20\">6-20</option>\n                        <option vale=\"21-100\">21-100</option>\n                        <option vale=\"100+\">100+</option>\n                    </select>\n                </div>\n                <div class=\"details-required\" id=\"details-number_of_people-required\">*required</div>\n                <div class=\"field-legend\">How many servers do you have? </div>\n                <div class=\"field-input\">\n                    <select id=\"details-number_of_servers\">\n                        <option value=\"\">-- Select --</option>\n                        <option vale=\"1-5\">1-5</option>\n                        <option vale=\"6-20\">6-20</option>\n                        <option vale=\"21-100\">21-100</option>\n                        <option vale=\"100+\">100+</option>\n                    </select>\n                </div>\n                <div class=\"details-required\" id=\"details-number_of_servers-required\">*required</div>\n                <div class=\"field-legend\">Where do you host your servers? </div>\n                <div class=\"field-input\" id=\"details-hosted\">\n                    <fieldset data-role=\"controlgroup\">\n                     	<input type=\"checkbox\" name=\"radio-choice\" id=\"AWS\" value=\"AWS\" />\n                     	<label for=\"AWS\">AWS</label>\n                     	<input type=\"checkbox\" name=\"radio-choice\" id=\"Rackspace\" value=\"Rackspace\" />\n                     	<label for=\"Rackspace\">Rackspace</label>\n                     	<input type=\"checkbox\" name=\"radio-choice\" id=\"Linode\" value=\"Linode\" />\n                     	<label for=\"Linode\">Linode</label>\n                     	<input type=\"checkbox\" name=\"radio-choice\" id=\"Softlayer\" value=\"Softlayer\" />\n                     	<label for=\"Softlayer\">Softlayer</label>\n                     	<input type=\"checkbox\" name=\"radio-choice\" id=\"Compute\" value=\"Compute\" />\n                     	<label for=\"Compute\">Google Compute Engine</label>\n                     	<input type=\"checkbox\" name=\"radio-choice\" id=\"Ocean\" value=\"Ocean\" />\n                     	<label for=\"Ocean\">Digital Ocean</label>\n                     	<input type=\"checkbox\" name=\"radio-choice\" id=\"Private\" value=\"Private\" />\n                     	<label for=\"Private\">Private Data Center</label>\n                     	<input type=\"checkbox\" name=\"radio-choice\" id=\"other\" value=\"other\" ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "hostedOther", {hash:{
    'target': ("view"),
    'on': ("change")
  },hashTypes:{'target': "STRING",'on': "STRING"},hashContexts:{'target': depth0,'on': depth0},contexts:[depth0],types:["STRING"],data:data})));
  data.buffer.push(" />\n                     	<label for=\"other\">Other(please specify)</label>\n                        <input type=\"text\" id=\"hosted-other\" disabled=\"disabled\" />\n                    </fieldset>\n                </div>\n                <div class=\"details-required\" id=\"details-host-required\">*required</div>\n\n                <a id=\"next-page\" data-role=\"button\" data-theme=\"b\" ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "nextPage", {hash:{
    'target': ("view")
  },hashTypes:{'target': "STRING"},hashContexts:{'target': depth0},contexts:[depth0],types:["STRING"],data:data})));
  data.buffer.push(">Next</a>\n            </div>\n            <div id=\"page-two\" style=\"display:none;\">\n                <div class=\"field-legend\">How did you discover mist.io? </div>\n                <div class=\"field-input\" id=\"details-discover\">\n                    <fieldset data-role=\"controlgroup\">\n                     	<input type=\"radio\" name=\"radio-discover\" id=\"blog\" value=\"blog\" ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "discoverDisableOther", {hash:{
    'target': ("view"),
    'on': ("change")
  },hashTypes:{'target': "STRING",'on': "STRING"},hashContexts:{'target': depth0,'on': depth0},contexts:[depth0],types:["ID"],data:data})));
  data.buffer.push(" />\n                     	<label for=\"blog\">Blog</label>\n                     	<input type=\"radio\" name=\"radio-discover\" id=\"friend\" value=\"friend\" ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "discoverDisableOther", {hash:{
    'target': ("view"),
    'on': ("change")
  },hashTypes:{'target': "STRING",'on': "STRING"},hashContexts:{'target': depth0,'on': depth0},contexts:[depth0],types:["ID"],data:data})));
  data.buffer.push(" />\n                     	<label for=\"friend\">Friend or colleague</label>\n                     	<input type=\"radio\" name=\"radio-discover\" id=\"search\" value=\"search\" ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "discoverDisableOther", {hash:{
    'target': ("view"),
    'on': ("change")
  },hashTypes:{'target': "STRING",'on': "STRING"},hashContexts:{'target': depth0,'on': depth0},contexts:[depth0],types:["ID"],data:data})));
  data.buffer.push(" />\n                     	<label for=\"search\">Search engine (e.g. Google, Yahoo!)</label>\n                     	<input type=\"radio\" name=\"radio-discover\" id=\"facebook\" value=\"facebook\" ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "discoverDisableOther", {hash:{
    'target': ("view"),
    'on': ("change")
  },hashTypes:{'target': "STRING",'on': "STRING"},hashContexts:{'target': depth0,'on': depth0},contexts:[depth0],types:["ID"],data:data})));
  data.buffer.push(" />\n                     	<label for=\"facebook\">Facebook</label>\n                     	<input type=\"radio\" name=\"radio-discover\" id=\"twitter\" value=\"twitter\" ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "discoverDisableOther", {hash:{
    'target': ("view"),
    'on': ("change")
  },hashTypes:{'target': "STRING",'on': "STRING"},hashContexts:{'target': depth0,'on': depth0},contexts:[depth0],types:["ID"],data:data})));
  data.buffer.push(" />\n                     	<label for=\"twitter\">Twitter</label>\n                     	<input type=\"radio\" name=\"radio-discover\" id=\"other\" value=\"other\" ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "discoverOther", {hash:{
    'target': ("view"),
    'on': ("change")
  },hashTypes:{'target': "STRING",'on': "STRING"},hashContexts:{'target': depth0,'on': depth0},contexts:[depth0],types:["ID"],data:data})));
  data.buffer.push(" />\n                     	<label for=\"other\">Other(please specify)</label>\n                        <input type=\"text\" id=\"discover-other\" disabled=\"disabled\" />\n                    </fieldset>\n                </div>\n\n                <div class=\"field-legend\">how satisfied are you with mist.io?</div>\n                <div class=\"field-input\">\n                    <select id=\"details-satisfied\">\n                        <option value=\"\">-- Select --</option>\n                        <option vale=\"excited\">Excited!</option>\n                        <option vale=\"itworks\">It works</option>\n                        <option vale=\"notsureyet\">Not sure yet</option>\n                        <option vale=\"disappointed\">Disappointed</option>\n                        <option vale=\"verydissapointed\">Very disappointed - I no longer use mist.io</option>\n                    </select>\n                </div>\n\n                <div class=\"field-legend\">Have you considered using similar services?</div>\n                <div class=\"field-input\" id=\"details-alternatives\">\n                    <fieldset data-role=\"controlgroup\">\n                     	<input type=\"radio\" name=\"radio-alternatives\" id=\"none\" value=\"none\" ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "alternativeNone", {hash:{
    'target': ("view"),
    'on': ("change")
  },hashTypes:{'target': "STRING",'on': "STRING"},hashContexts:{'target': depth0,'on': depth0},contexts:[depth0],types:["ID"],data:data})));
  data.buffer.push(" />\n                     	<label for=\"none\">No</label>\n                     	<input type=\"radio\" name=\"radio-alternatives\" id=\"other\" value=\"other\" ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "alternativeOther", {hash:{
    'target': ("view"),
    'on': ("change")
  },hashTypes:{'target': "STRING",'on': "STRING"},hashContexts:{'target': depth0,'on': depth0},contexts:[depth0],types:["ID"],data:data})));
  data.buffer.push(" />\n                     	<label for=\"other\">Yes, I would use:</label>\n                        <input type=\"text\" id=\"alternatives-other\" disabled=\"disabled\" />\n                    </fieldset>\n                </div>\n\n                <div class=\"field-legend\">How can we improve mist.io to better meet your needs?</div>\n                <div class=\"field-input\">\n                    <textarea cols=\"40\" rows=\"8\" name=\"textarea\" id=\"details-improve\"></textarea>\n                </div>\n\n                <a id=\"prev-page\" data-role=\"button\" data-theme=\"b\" ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "prevPage", {hash:{
    'target': ("view")
  },hashTypes:{'target': "STRING"},hashContexts:{'target': depth0},contexts:[depth0],types:["STRING"],data:data})));
  data.buffer.push(">Previous</a>\n                <a id=\"send-feedback\" data-role=\"button\" data-theme=\"b\" ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "sendFeedback", {hash:{
    'target': ("view")
  },hashTypes:{'target': "STRING"},hashContexts:{'target': depth0},contexts:[depth0],types:["STRING"],data:data})));
  data.buffer.push(">Send</a>\n                <div class=\"ajax-loader\"></div>\n            </div>\n        </div>\n    </div>\n    \n");
  return buffer;
  
});
Ember.TEMPLATES["home"] = Ember.Handlebars.template(function anonymous(Handlebars,depth0,helpers,partials,data) {
this.compilerInfo = [4,'>= 1.0.0'];
helpers = this.merge(helpers, Ember.Handlebars.helpers); data = data || {};
  var buffer = '', stack1, escapeExpression=this.escapeExpression, self=this;

function program1(depth0,data) {
  
  
  data.buffer.push("Change Password");
  }

function program3(depth0,data) {
  
  
  data.buffer.push("Set Password");
  }

function program5(depth0,data) {
  
  
  data.buffer.push("\n                        <div class=\"ajax-loader\"></div>\n                    ");
  }

function program7(depth0,data) {
  
  var buffer = '';
  data.buffer.push("\n                ");
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "Mist.PlanView", {hash:{
    'planBinding': ("this")
  },hashTypes:{'planBinding': "STRING"},hashContexts:{'planBinding': depth0},contexts:[depth0],types:["ID"],data:data})));
  data.buffer.push("\n            ");
  return buffer;
  }

function program9(depth0,data) {
  
  var buffer = '';
  data.buffer.push("\n    <div id=\"invoice\" data-role=\"collapsible\" data-collapsed=\"true\">\n        <h3>Invoice and Payments</h3>\n        <div class=\"details-container\">\n            <div data-role=\"fieldcontain\">\n                <label for=\"current-card\">Your credit card:</label>\n                ");
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "Mist.TextField", {hash:{
    'id': ("current-card"),
    'class': ("ui-disabled"),
    'valueBinding': ("Mist.detailsController.creditCardDummy")
  },hashTypes:{'id': "STRING",'class': "STRING",'valueBinding': "STRING"},hashContexts:{'id': depth0,'class': depth0,'valueBinding': depth0},contexts:[depth0],types:["ID"],data:data})));
  data.buffer.push("\n            </div>\n            <div data-role=\"fieldcontain\">\n                <label for=\"change-card\"></label>\n                <div id=\"change-card\">\n                    <a data-theme=\"d\"\n                       data-role=\"button\"\n                       ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "submitNewCard", {hash:{
    'target': ("view")
  },hashTypes:{'target': "STRING"},hashContexts:{'target': depth0},contexts:[depth0],types:["STRING"],data:data})));
  data.buffer.push(">Change credit card</a>\n                </div>\n            </div>\n        </div>\n    </div>\n    ");
  return buffer;
  }

function program11(depth0,data) {
  
  var buffer = '', stack1;
  data.buffer.push("\n    <div id=\"subscription-history\" data-role=\"collapsible\" data-collapsed=\"true\">\n        <h3>Subscription History</h3>\n        <div class=\"plan-records\">\n            <div class=\"plan-record plan-end head\">\n                <span class=\"plan-date\">Date</span>\n                <span class=\"plan-title\">Plan</span>\n                <span class=\"plan-head-action plan-title\">Action</span>\n            </div>\n            ");
  stack1 = helpers.each.call(depth0, "Mist.subscriptionController.content", {hash:{},hashTypes:{},hashContexts:{},inverse:self.noop,fn:self.program(12, program12, data),contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("\n        </div>\n    </div>\n    ");
  return buffer;
  }
function program12(depth0,data) {
  
  var buffer = '', stack1;
  data.buffer.push("\n                <div ");
  data.buffer.push(escapeExpression(helpers['bind-attr'].call(depth0, {hash:{
    'class': (":plan-record this.isStart::plan-end")
  },hashTypes:{'class': "STRING"},hashContexts:{'class': depth0},contexts:[],types:[],data:data})));
  data.buffer.push(">\n                    <span class=\"plan-date\">");
  stack1 = helpers._triageMustache.call(depth0, "date", {hash:{},hashTypes:{},hashContexts:{},contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("</span>\n                    <span class=\"plan-title\">");
  stack1 = helpers._triageMustache.call(depth0, "title", {hash:{},hashTypes:{},hashContexts:{},contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("\n                    ");
  stack1 = helpers['if'].call(depth0, "isTrial", {hash:{},hashTypes:{},hashContexts:{},inverse:self.program(15, program15, data),fn:self.program(13, program13, data),contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("\n                    </span>\n                    <span class=\"plan-action\">");
  stack1 = helpers._triageMustache.call(depth0, "planAction", {hash:{},hashTypes:{},hashContexts:{},contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("</span>\n                </div>\n            ");
  return buffer;
  }
function program13(depth0,data) {
  
  
  data.buffer.push("\n                        (trial)\n                    ");
  }

function program15(depth0,data) {
  
  var buffer = '', stack1;
  data.buffer.push(" ");
  stack1 = helpers['if'].call(depth0, "promo_code", {hash:{},hashTypes:{},hashContexts:{},inverse:self.noop,fn:self.program(16, program16, data),contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push(" ");
  return buffer;
  }
function program16(depth0,data) {
  
  
  data.buffer.push("\n                        (promo)\n                    ");
  }

function program18(depth0,data) {
  
  
  data.buffer.push("\n            <label for=\"current-password\">Current Password:</label>\n            <input type=\"password\" data-mini=\"true\" id=\"current-password\"/>\n        ");
  }

function program20(depth0,data) {
  
  
  data.buffer.push("\n            <div class=\"ajax-loader\"></div>\n        ");
  }

  data.buffer.push("<div data-role=\"header\" data-theme=\"b\">\n\n    <a class=\"responsive-button\" data-icon=\"home\" href=\"/\">Home</a>\n\n    <h1>mist.io - account settings</h1>\n\n    ");
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "Mist.UserMenuView", {hash:{},hashTypes:{},hashContexts:{},contexts:[depth0],types:["ID"],data:data})));
  data.buffer.push("\n\n</div>\n\n<div data-role=\"content\" id=\"home\">\n\n    <div id=\"email-container\">\n        <h1 id=\"account-email\">");
  stack1 = helpers._triageMustache.call(depth0, "Mist.email", {hash:{},hashTypes:{},hashContexts:{},contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("</h1>\n    </div>\n\n    <div id=\"password-container\">\n        <a id=\"change-password\"\n           data-role=\"button\"\n           data-theme=\"d\"\n           ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "changePasswordClicked", {hash:{
    'target': ("view")
  },hashTypes:{'target': "STRING"},hashContexts:{'target': depth0},contexts:[depth0],types:["STRING"],data:data})));
  data.buffer.push(">\n           ");
  stack1 = helpers['if'].call(depth0, "view.hasPass", {hash:{},hashTypes:{},hashContexts:{},inverse:self.program(3, program3, data),fn:self.program(1, program1, data),contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("</a>\n    </div>\n\n    <!--\n\n        ACCOUNT DETAILS\n\n    -->\n\n    <div id=\"account-details\" data-role=\"collapsible\" data-collapsed=\"true\">\n        <h3>Account Details</h3>\n        <div class=\"details-container\">\n            <div data-role=\"fieldcontain\">\n                <label for=\"details-first-name\">What's your first name?</label>\n                ");
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "Mist.TextField", {hash:{
    'id': ("details-first-name"),
    'valueBinding': ("Mist.detailsController.detailsFirstName")
  },hashTypes:{'id': "STRING",'valueBinding': "STRING"},hashContexts:{'id': depth0,'valueBinding': depth0},contexts:[depth0],types:["ID"],data:data})));
  data.buffer.push("\n            </div>\n            <div data-role=\"fieldcontain\">\n                <label for=\"details-first-name\">What's your last name?</label>\n                ");
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "Mist.TextField", {hash:{
    'id': ("details-last-name"),
    'valueBinding': ("Mist.detailsController.detailsLastName")
  },hashTypes:{'id': "STRING",'valueBinding': "STRING"},hashContexts:{'id': depth0,'valueBinding': depth0},contexts:[depth0],types:["ID"],data:data})));
  data.buffer.push("\n            </div>\n            <div data-role=\"fieldcontain\">\n                <label for=\"details-first-name\">What's your company's name?</label>\n                ");
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "Mist.TextField", {hash:{
    'id': ("details-company-name"),
    'valueBinding': ("Mist.detailsController.detailsCompanyName")
  },hashTypes:{'id': "STRING",'valueBinding': "STRING"},hashContexts:{'id': depth0,'valueBinding': depth0},contexts:[depth0],types:["ID"],data:data})));
  data.buffer.push("\n            </div>\n            <div data-role=\"fieldcontain\">\n                <label for=\"details-country\">Where is your business located?</label>\n                <select id=\"details-country\">\n                    ");
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "Mist.CountriesView", {hash:{},hashTypes:{},hashContexts:{},contexts:[depth0],types:["ID"],data:data})));
  data.buffer.push("\n                </select>\n            </div>\n            <div data-role=\"fieldcontain\">\n                <label for=\"details-num-of-people\">How many people work there?</label>\n                <select id=\"details-num-of-people\">\n                    <option value=\"\">-- Select --</option>\n                    <option value=\"1-5\">1-5</option>\n                    <option value=\"6-20\">6-20</option>\n                    <option value=\"21-100\">21-100</option>\n                    <option value=\"100+\">100+</option>\n                </select>\n            </div>\n            <div data-role=\"fieldcontain\">\n                <label for=\"details-num-of-servers\">How many servers do you have?</label>\n                <select id=\"details-num-of-servers\">\n                    <option value=\"\">-- Select --</option>\n                    <option value=\"1-5\">1-5</option>\n                    <option value=\"6-20\">6-20</option>\n                    <option value=\"21-100\">21-100</option>\n                    <option value=\"100+\">100+</option>\n                </select>\n            </div>\n            <div data-role=\"fieldcontain\">\n                <label id=\"details-loader\" for=\"save-details\">\n                    ");
  stack1 = helpers['if'].call(depth0, "Mist.detailsController.savingDetails", {hash:{},hashTypes:{},hashContexts:{},inverse:self.noop,fn:self.program(5, program5, data),contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("\n                </label>\n                <div id=\"save-details\">\n                    <a data-role=\"button\"\n                       data-theme=\"d\"\n                       ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "saveDetails", {hash:{
    'target': ("view")
  },hashTypes:{'target': "STRING"},hashContexts:{'target': depth0},contexts:[depth0],types:["STRING"],data:data})));
  data.buffer.push(">Save Details</a>\n                </div>\n            </div>\n        </div>\n    </div>\n\n    <!--\n\n        BILLING\n\n    -->\n\n    <div id=\"billing\" data-role=\"collapsible\" data-collapsed=\"false\">\n        <h3>Billing</h3>\n        <div>\n            ");
  stack1 = helpers.each.call(depth0, "Mist.plansController.content", {hash:{},hashTypes:{},hashContexts:{},inverse:self.noop,fn:self.program(7, program7, data),contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("\n        </div>\n    </div>\n\n    <!--\n\n        INVOICE AND PAYMENTS\n\n    -->\n\n    ");
  stack1 = helpers['if'].call(depth0, "Mist.detailsController.detailsCreditCard", {hash:{},hashTypes:{},hashContexts:{},inverse:self.noop,fn:self.program(9, program9, data),contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("\n\n    <!--\n\n        SUBSCRIPTION HISTORY\n\n    -->\n\n    ");
  stack1 = helpers['if'].call(depth0, "Mist.plan_records", {hash:{},hashTypes:{},hashContexts:{},inverse:self.noop,fn:self.program(11, program11, data),contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("\n\n</div>\n\n\n<div id=\"change-password-dialog\" class=\"large-popup\" data-role=\"popup\" data-overlay-theme=\"b\" data-transition=\"flip\">\n    <div data-role=\"header\" data-theme=\"b\">\n        <h1>");
  stack1 = helpers['if'].call(depth0, "view.hasPass", {hash:{},hashTypes:{},hashContexts:{},inverse:self.program(3, program3, data),fn:self.program(1, program1, data),contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("</h1>\n    </div>\n    <div data-role=\"content\" data-theme=\"a\">\n\n        ");
  stack1 = helpers['if'].call(depth0, "view.hasPass", {hash:{},hashTypes:{},hashContexts:{},inverse:self.noop,fn:self.program(18, program18, data),contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("\n\n        <label for=\"new-password\">New Password:</label>\n        <input type=\"password\" data-mini=\"true\" id=\"new-password\"/>\n        <label for=\"repeat-password\">Confirm New Password:</label>\n        <input type=\"password\" data-mini=\"true\" id=\"repeat-password\"/>\n        ");
  stack1 = helpers['if'].call(depth0, "view.savingPassword", {hash:{},hashTypes:{},hashContexts:{},inverse:self.noop,fn:self.program(20, program20, data),contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("\n        <div class=\"btn-full ok-cancel\" data-role=\"controlgroup\" data-type=\"horizontal\">\n            <button id=\"button-back-password\" ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "closePasswordDialog", {hash:{
    'target': ("view")
  },hashTypes:{'target': "STRING"},hashContexts:{'target': depth0},contexts:[depth0],types:["STRING"],data:data})));
  data.buffer.push(">Back</button>\n            <button data-theme=\"d\" id=\"button-change-password\" ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "submitPassword", {hash:{
    'target': ("view")
  },hashTypes:{'target': "STRING"},hashContexts:{'target': depth0},contexts:[depth0],types:["STRING"],data:data})));
  data.buffer.push(">Save</button>\n        </div>\n    </div>\n</div>\n\n\n<div id=\"cancel-plan-popup\" class=\"text-align large-popup\" data-role=\"popup\" data-overlay-theme=\"b\" data-transition=\"flip\">\n    <div data-role=\"header\" data-theme=\"b\">\n        <h1>Cancel subscription</h1>\n    </div>\n    <div data-role=\"content\" data-theme=\"a\">\n        <p>By downgrading to the Lite plan, monitoring and automation will be disabled for all of your machines.</p>\n        <p>Do you want to continue?</p>\n        <div class=\"ok-cancel\" data-role=\"controlgroup\" data-type=\"horizontal\">\n            <button data-theme=\"d\" ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "rejectCancelation", {hash:{
    'target': ("view")
  },hashTypes:{'target': "STRING"},hashContexts:{'target': depth0},contexts:[depth0],types:["STRING"],data:data})));
  data.buffer.push(">No</button>\n            <button ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "confirmCancelation", {hash:{
    'target': ("view")
  },hashTypes:{'target': "STRING"},hashContexts:{'target': depth0},contexts:[depth0],types:["STRING"],data:data})));
  data.buffer.push(">Yes</button>\n        </div>\n    </div>\n</div>\n\n\n<div id=\"change-plan-dialog\" class=\"text-align large-popup\" data-role=\"popup\" data-overlay-theme=\"b\" data-transition=\"flip\">\n    <div data-role=\"header\" data-theme=\"b\">\n        <h1>Change Subscription</h1>\n    </div>\n    <div data-role=\"content\" data-theme=\"a\">\n        <p>You are about to <span id=\"change-plan-action\"></span>. Click yes to continue.</p>\n        <a id=\"have-promo-link\" ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "havePromoClicked", {hash:{
    'target': ("view")
  },hashTypes:{'target': "STRING"},hashContexts:{'target': depth0},contexts:[depth0],types:["STRING"],data:data})));
  data.buffer.push(">Do you have a promo code?</a>\n        <div id=\"purchase-promo-bundle\">\n            <label for=\"promo-code\">Promo code (optional):</label>\n            ");
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "Mist.TextField", {hash:{
    'id': ("promo-code"),
    'valueBinding': ("Mist.subscriptionController.promoCode")
  },hashTypes:{'id': "STRING",'valueBinding': "STRING"},hashContexts:{'id': depth0,'valueBinding': depth0},contexts:[depth0],types:["ID"],data:data})));
  data.buffer.push("\n        </div>\n        <div data-role=\"controlgroup\" class=\"btn-full ok-cancel\" data-type=\"horizontal\">\n            <button ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "cancelChangePlan", {hash:{
    'target': ("view")
  },hashTypes:{'target': "STRING"},hashContexts:{'target': depth0},contexts:[depth0],types:["STRING"],data:data})));
  data.buffer.push(">No</button>\n            <button data-theme=\"d\" ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "confirmChangePlan", {hash:{
    'target': ("view")
  },hashTypes:{'target': "STRING"},hashContexts:{'target': depth0},contexts:[depth0],types:["STRING"],data:data})));
  data.buffer.push(">Yes</button>\n        </div>\n    </div>\n</div>\n\n\n<div id=\"info-popup\" data-role=\"popup\" data-overlay-theme=\"b\" data-transition=\"flip\">\n    <div data-role=\"header\" data-theme=\"b\">\n        <h1>Contact info</h1>\n    </div>\n    <div data-role=\"content\" data-theme=\"a\">\n        <p>Your Enterprise plan is just around the corner!</p>\n        <p>Contact us in the most conventient way for you</p>\n        <p></p>\n        <p><strong>Phone: </strong>+1-650-666-9298</p>\n        <p></p>\n        <p><strong>Email: </strong>info@mist.io</p>\n        <p></p>\n        <p></p>\n        <p>Mist.io Inc, 620 Folsom St, San Francisco, CA 94107</p>\n        <button ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "closeInfo", {hash:{
    'target': ("view")
  },hashTypes:{'target': "STRING"},hashContexts:{'target': depth0},contexts:[depth0],types:["STRING"],data:data})));
  data.buffer.push(">OK</button>\n    </div>\n</div>\n\n");
  data.buffer.push(escapeExpression(helpers.view.call(depth0, "Mist.MessageBoxView", {hash:{},hashTypes:{},hashContexts:{},contexts:[depth0],types:["ID"],data:data})));
  data.buffer.push("\n\n\n<div id=\"please-wait\" class=\"text-align\" data-role=\"popup\" data-overlay-theme=\"a\" data-dismissible=\"false\">\n    <div data-role=\"header\" data-theme=\"b\">\n        <h1>Loading</h1>\n    </div>\n    <div data-role=\"content\" data-theme=\"a\">\n        <p>Please wait ...</p>\n        <div class=\"ajax-loader\"></div>\n    </div>\n</div>\n");
  return buffer;
  
});
Ember.TEMPLATES["messagebox"] = Ember.Handlebars.template(function anonymous(Handlebars,depth0,helpers,partials,data) {
this.compilerInfo = [4,'>= 1.0.0'];
helpers = this.merge(helpers, Ember.Handlebars.helpers); data = data || {};
  var buffer = '', stack1, escapeExpression=this.escapeExpression;


  data.buffer.push("\n    <div id=\"message-box\" data-role=\"popup\" data-overlay-theme=\"a\" >\n        <div data-role=\"header\">\n            <h1>");
  stack1 = helpers._triageMustache.call(depth0, "Mist.notificationController.msgHeader", {hash:{},hashTypes:{},hashContexts:{},contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("</h1>\n        </div>\n        <div data-role=\"content\" data-theme=\"c\">\n            <p>");
  stack1 = helpers._triageMustache.call(depth0, "Mist.notificationController.msgPart1", {hash:{},hashTypes:{},hashContexts:{},contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("</p>\n            <p>");
  stack1 = helpers._triageMustache.call(depth0, "Mist.notificationController.msgPart2", {hash:{},hashTypes:{},hashContexts:{},contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("</p>\n            <p>");
  stack1 = helpers._triageMustache.call(depth0, "Mist.notificationController.msgPart3", {hash:{},hashTypes:{},hashContexts:{},contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("</p>\n            <p id=\"message-ps\">");
  stack1 = helpers._triageMustache.call(depth0, "Mist.notificationController.msgPart4", {hash:{},hashTypes:{},hashContexts:{},contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("</p>\n        </div>\n        <button ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "closeMessage", {hash:{
    'target': ("view")
  },hashTypes:{'target': "STRING"},hashContexts:{'target': depth0},contexts:[depth0],types:["STRING"],data:data})));
  data.buffer.push(">OK</button>\n    </div>");
  return buffer;
  
});
Ember.TEMPLATES["plan"] = Ember.Handlebars.template(function anonymous(Handlebars,depth0,helpers,partials,data) {
this.compilerInfo = [4,'>= 1.0.0'];
helpers = this.merge(helpers, Ember.Handlebars.helpers); data = data || {};
  var buffer = '', stack1, self=this, escapeExpression=this.escapeExpression;

function program1(depth0,data) {
  
  var buffer = '', stack1;
  data.buffer.push("\n            ");
  stack1 = helpers['if'].call(depth0, "view.plan.isTrial", {hash:{},hashTypes:{},hashContexts:{},inverse:self.noop,fn:self.program(2, program2, data),contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("\n        ");
  return buffer;
  }
function program2(depth0,data) {
  
  
  data.buffer.push("\n                (trial)\n            ");
  }

function program4(depth0,data) {
  
  var buffer = '', stack1;
  data.buffer.push("\n            ");
  stack1 = helpers.unless.call(depth0, "view.plan.promo.notUsed", {hash:{},hashTypes:{},hashContexts:{},inverse:self.noop,fn:self.program(5, program5, data),contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("\n        ");
  return buffer;
  }
function program5(depth0,data) {
  
  
  data.buffer.push("\n                (promo)\n            ");
  }

function program7(depth0,data) {
  
  var buffer = '', stack1;
  data.buffer.push("\n                <strike>\n                    ");
  stack1 = helpers._triageMustache.call(depth0, "view.priceText", {hash:{},hashTypes:{},hashContexts:{},contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("\n                </strike>\n            ");
  return buffer;
  }

function program9(depth0,data) {
  
  var buffer = '', stack1;
  data.buffer.push("\n                ");
  stack1 = helpers._triageMustache.call(depth0, "view.priceText", {hash:{},hashTypes:{},hashContexts:{},contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("\n            ");
  return buffer;
  }

function program11(depth0,data) {
  
  var buffer = '', stack1;
  data.buffer.push("\n                ");
  stack1 = helpers._triageMustache.call(depth0, "view.plan.description", {hash:{},hashTypes:{},hashContexts:{},contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("\n            ");
  return buffer;
  }

function program13(depth0,data) {
  
  var buffer = '', stack1;
  data.buffer.push("\n                ");
  stack1 = helpers._triageMustache.call(depth0, "view.plan.machine_limit", {hash:{},hashTypes:{},hashContexts:{},contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push(" monitored servers\n            ");
  return buffer;
  }

function program15(depth0,data) {
  
  var buffer = '', stack1;
  data.buffer.push("\n                ");
  stack1 = helpers._triageMustache.call(depth0, "view.plan.promo.description", {hash:{},hashTypes:{},hashContexts:{},contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("\n            ");
  return buffer;
  }

function program17(depth0,data) {
  
  var buffer = '';
  data.buffer.push("\n\n            <!--\n                It's a priority to show promo offers on the button.\n                So, if there is an available promo, we show \"Get it!\" no matter what.\n            -->\n\n            <a class=\"purchase-btn\"\n               data-role=\"button\"\n               data-theme=\"d\"\n               ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "purchaseClicked", {hash:{
    'target': ("view")
  },hashTypes:{'target': "STRING"},hashContexts:{'target': depth0},contexts:[depth0],types:["STRING"],data:data})));
  data.buffer.push(">\n                   <div>Get it!</div>\n            </a>\n\n        ");
  return buffer;
  }

function program19(depth0,data) {
  
  var buffer = '', stack1;
  data.buffer.push(" ");
  stack1 = helpers['if'].call(depth0, "view.priceText", {hash:{},hashTypes:{},hashContexts:{},inverse:self.program(37, program37, data),fn:self.program(20, program20, data),contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push(" ");
  return buffer;
  }
function program20(depth0,data) {
  
  var buffer = '', stack1;
  data.buffer.push("\n\n            <!--\n                Next, we have the plans that have a price. You might say:\n                \"Hey, every plan has a price, even the Lite ($0)!\".That's true\n                my friend, however we do not show a price for the Enterprise plan.\n                But what if the name of this plan changes for some reason?\n                In order to stay away from trouble, only the price is being\n                checked. If the price exists, you can buy it on the spot.\n            -->\n\n            ");
  stack1 = helpers['if'].call(depth0, "view.plan.isUpgrade", {hash:{},hashTypes:{},hashContexts:{},inverse:self.program(26, program26, data),fn:self.program(21, program21, data),contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("\n\n        ");
  return buffer;
  }
function program21(depth0,data) {
  
  var buffer = '', stack1;
  data.buffer.push("\n                ");
  stack1 = helpers['if'].call(depth0, "view.plan.isIbmPlan", {hash:{},hashTypes:{},hashContexts:{},inverse:self.program(24, program24, data),fn:self.program(22, program22, data),contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("\n            ");
  return buffer;
  }
function program22(depth0,data) {
  
  var buffer = '';
  data.buffer.push("\n                    <a class=\"purchase-btn\"\n                        data-role=\"button\"\n                        data-theme=\"a\"\n                        target=\"_blank\"\n                        ");
  data.buffer.push(escapeExpression(helpers['bind-attr'].call(depth0, {hash:{
    'href': ("ibmMarketplaceUrl")
  },hashTypes:{'href': "STRING"},hashContexts:{'href': depth0},contexts:[],types:[],data:data})));
  data.buffer.push(">\n                            <div>Upgrade in the IBM Marketplace</div>\n                    </a>\n                ");
  return buffer;
  }

function program24(depth0,data) {
  
  var buffer = '';
  data.buffer.push("\n                    <a class=\"purchase-btn\"\n                       data-role=\"button\"\n                       data-theme=\"d\"\n                       ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "purchaseClicked", {hash:{
    'target': ("view")
  },hashTypes:{'target': "STRING"},hashContexts:{'target': depth0},contexts:[depth0],types:["STRING"],data:data})));
  data.buffer.push(">\n                           <div>Upgrade</div>\n                    </a>\n                ");
  return buffer;
  }

function program26(depth0,data) {
  
  var buffer = '', stack1;
  data.buffer.push(" ");
  stack1 = helpers['if'].call(depth0, "view.plan.isCurrentPlan", {hash:{},hashTypes:{},hashContexts:{},inverse:self.program(32, program32, data),fn:self.program(27, program27, data),contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push(" ");
  return buffer;
  }
function program27(depth0,data) {
  
  var buffer = '', stack1;
  data.buffer.push("\n\n                <!--\n                    If the users plan is about to expire,\n                    let him renew it. Otherwise disable the button\n                -->\n\n                ");
  stack1 = helpers['if'].call(depth0, "view.expirationDate", {hash:{},hashTypes:{},hashContexts:{},inverse:self.program(30, program30, data),fn:self.program(28, program28, data),contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("\n            ");
  return buffer;
  }
function program28(depth0,data) {
  
  var buffer = '';
  data.buffer.push("\n                    <a class=\"purchase-btn\"\n                       data-role=\"button\"\n                       data-theme=\"d\"\n                       ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "purchaseClicked", {hash:{
    'target': ("view")
  },hashTypes:{'target': "STRING"},hashContexts:{'target': depth0},contexts:[depth0],types:["STRING"],data:data})));
  data.buffer.push(">\n                           <div>Renew</div>\n                    </a>\n                ");
  return buffer;
  }

function program30(depth0,data) {
  
  
  data.buffer.push("\n                    <a class=\"purchase-btn ui-state-disabled\"\n                       data-role=\"button\"\n                       data-theme=\"d\">\n                           <div>Your plan</div>\n                    </a>\n                ");
  }

function program32(depth0,data) {
  
  var buffer = '', stack1;
  data.buffer.push("\n                ");
  stack1 = helpers['if'].call(depth0, "view.plan.isIbmPlan", {hash:{},hashTypes:{},hashContexts:{},inverse:self.program(35, program35, data),fn:self.program(33, program33, data),contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("\n            ");
  return buffer;
  }
function program33(depth0,data) {
  
  var buffer = '';
  data.buffer.push("\n                    <a class=\"purchase-btn\"\n                        data-role=\"button\"\n                        data-theme=\"a\"\n                        target=\"_blank\"\n                        ");
  data.buffer.push(escapeExpression(helpers['bind-attr'].call(depth0, {hash:{
    'href': ("ibmMarketplaceUrl")
  },hashTypes:{'href': "STRING"},hashContexts:{'href': depth0},contexts:[],types:[],data:data})));
  data.buffer.push(">\n                            <div>Downgrade in the IBM Marketplace</div>\n                    </a>\n                ");
  return buffer;
  }

function program35(depth0,data) {
  
  var buffer = '';
  data.buffer.push("\n                    <a class=\"purchase-btn\"\n                        data-role=\"button\"\n                        data-theme=\"a\"\n                        ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "purchaseClicked", {hash:{
    'target': ("view")
  },hashTypes:{'target': "STRING"},hashContexts:{'target': depth0},contexts:[depth0],types:["STRING"],data:data})));
  data.buffer.push(">\n                            <div>Downgrade</div>\n                    </a>\n                ");
  return buffer;
  }

function program37(depth0,data) {
  
  var buffer = '', stack1;
  data.buffer.push("\n\n            <!--\n                Finally, we have the plan(s) that do not have a price.\n                And the only way to purchase them is to get in touch\n                with us!\n            -->\n\n            ");
  stack1 = helpers['if'].call(depth0, "view.plan.isCurrentPlan", {hash:{},hashTypes:{},hashContexts:{},inverse:self.program(40, program40, data),fn:self.program(38, program38, data),contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("\n\n        ");
  return buffer;
  }
function program38(depth0,data) {
  
  
  data.buffer.push("\n                <a class=\"purchase-btn ui-state-disabled\"\n                   data-role=\"button\"\n                   data-theme=\"d\">\n                       <div>Your plan</div>\n                </a>\n            ");
  }

function program40(depth0,data) {
  
  var buffer = '';
  data.buffer.push("\n                <a class=\"purchase-btn\"\n                   data-role=\"button\"\n                   data-theme=\"d\"\n                   ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "infoClicked", {hash:{
    'target': ("view")
  },hashTypes:{'target': "STRING"},hashContexts:{'target': depth0},contexts:[depth0],types:["STRING"],data:data})));
  data.buffer.push(">\n                       <div>Info</div>\n                </a>\n            ");
  return buffer;
  }

function program42(depth0,data) {
  
  var buffer = '', stack1;
  data.buffer.push("\n            expires on ");
  stack1 = helpers._triageMustache.call(depth0, "view.expirationDate", {hash:{},hashTypes:{},hashContexts:{},contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("\n        ");
  return buffer;
  }

  data.buffer.push("<div ");
  data.buffer.push(escapeExpression(helpers['bind-attr'].call(depth0, {hash:{
    'class': (":plan isCurrentPlan:current")
  },hashTypes:{'class': "STRING"},hashContexts:{'class': depth0},contexts:[],types:[],data:data})));
  data.buffer.push(">\n    <div class=\"plan-title\">\n\n        ");
  stack1 = helpers._triageMustache.call(depth0, "view.plan.title", {hash:{},hashTypes:{},hashContexts:{},contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("\n\n        ");
  stack1 = helpers.unless.call(depth0, "view.plan.promo", {hash:{},hashTypes:{},hashContexts:{},inverse:self.program(4, program4, data),fn:self.program(1, program1, data),contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("\n\n    </div>\n    <div class=\"plan-body\">\n        <div class=\"plan-price\">\n            ");
  stack1 = helpers['if'].call(depth0, "view.plan.promo", {hash:{},hashTypes:{},hashContexts:{},inverse:self.program(9, program9, data),fn:self.program(7, program7, data),contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("\n        </div>\n        <div class=\"plan-discount-price\">\n            ");
  stack1 = helpers._triageMustache.call(depth0, "view.discountedPriceText", {hash:{},hashTypes:{},hashContexts:{},contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("\n        </div>\n        <div class=\"plan-description\">\n            ");
  stack1 = helpers['if'].call(depth0, "view.plan.description", {hash:{},hashTypes:{},hashContexts:{},inverse:self.program(13, program13, data),fn:self.program(11, program11, data),contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("\n        </div>\n        <div class=\"plan-discount-description\">\n            ");
  stack1 = helpers['if'].call(depth0, "view.plan.promo", {hash:{},hashTypes:{},hashContexts:{},inverse:self.noop,fn:self.program(15, program15, data),contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("\n        </div>\n    </div>\n    <div class=\"plan-button\">\n\n        <!--\n            This thing is confusing, so let's take it one step at a time\n        -->\n\n        ");
  stack1 = helpers['if'].call(depth0, "view.plan.promo.notUsed", {hash:{},hashTypes:{},hashContexts:{},inverse:self.program(19, program19, data),fn:self.program(17, program17, data),contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("\n\n        <!--\n            And that concludes your tutorial on the plan button\n        -->\n\n    </div>\n    <div class=\"plan-expiration\">\n        ");
  stack1 = helpers['if'].call(depth0, "view.expirationDate", {hash:{},hashTypes:{},hashContexts:{},inverse:self.noop,fn:self.program(42, program42, data),contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("\n    </div>\n</div>");
  return buffer;
  
});
Ember.TEMPLATES["user_menu"] = Ember.Handlebars.template(function anonymous(Handlebars,depth0,helpers,partials,data) {
this.compilerInfo = [4,'>= 1.0.0'];
helpers = this.merge(helpers, Ember.Handlebars.helpers); data = data || {};
  var buffer = '', stack1, escapeExpression=this.escapeExpression, self=this;

function program1(depth0,data) {
  
  var buffer = '';
  data.buffer.push("\n        <img class=\"gravatar-image\" ");
  data.buffer.push(escapeExpression(helpers['bind-attr'].call(depth0, {hash:{
    'src': ("view.gravatarURL")
  },hashTypes:{'src': "STRING"},hashContexts:{'src': depth0},contexts:[],types:[],data:data})));
  data.buffer.push("/>\n    ");
  return buffer;
  }

function program3(depth0,data) {
  
  
  data.buffer.push("\n        <img class=\"gravatar-image\" src=\"resources/images/user.png\" />\n    ");
  }

  data.buffer.push("<a id=\"me-btn\"\n   class=\"ui-btn-right\"\n   data-role=\"button\"\n   ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "meClicked", {hash:{
    'target': ("view")
  },hashTypes:{'target': "STRING"},hashContexts:{'target': depth0},contexts:[depth0],types:["STRING"],data:data})));
  data.buffer.push(">\n    ");
  stack1 = helpers['if'].call(depth0, "view.gravatarURL", {hash:{},hashTypes:{},hashContexts:{},inverse:self.program(3, program3, data),fn:self.program(1, program1, data),contexts:[depth0],types:["ID"],data:data});
  if(stack1 || stack1 === 0) { data.buffer.push(stack1); }
  data.buffer.push("\n    &nbsp;</a>\n\n<div id=\"user-menu-popup\" data-role=\"popup\" data-position-to=\"#me-btn\" data-theme=\"b\" data-overlay-theme=\"b\" data-transition=\"flip\">\n\n    <div data-role=\"content\">\n\n        <a href=\"http://docs.mist.io/contact\"\n           target=\"_blank\"\n           data-role=\"button\"\n           data-mini=\"true\">Support</a>\n\n        <a data-role=\"button\" data-mini=\"true\" ");
  data.buffer.push(escapeExpression(helpers.action.call(depth0, "logoutClicked", {hash:{
    'target': ("view")
  },hashTypes:{'target': "STRING"},hashContexts:{'target': depth0},contexts:[depth0],types:["STRING"],data:data})));
  data.buffer.push(">Logout</a>\n\n    </div>\n\n</div>");
  return buffer;
  
});
    callback();
  }
});
