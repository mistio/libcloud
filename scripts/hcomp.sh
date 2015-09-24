#!/bin/bash
################################################################################
#
#	Step 1: Generate javascript to require and compile all templates.
#   This code gets executed only when JS_BUILD equals to false
#
#   Step 2: Compile the same tempaltes for faster loading times.
#   Pre-compiled templates get evaluated only when JS_BUILD equals to true
#
#   Dependencies:
#   https://github.com/npm/npm
#   grunt-ember-templates
#   grunt-cli
#
################################################################################


# Define globals
OUT_PATH=""
FILE_COUNT=""
TEMPLATES_DIR_MANAGE="src/mist/core/static/manage/js/app/templates"
OUT_PATH_MANAGE="$TEMPLATES_DIR_MANAGE/templates.js"
TEMPLATES_DIR_ACCOUNT="src/mist/core/static/account/js/app/templates"
OUT_PATH_ACCOUNT="$TEMPLATES_DIR_ACCOUNT/templates.js"

################################################################################
#  Function: generateScript
#  Description: Implement step 1, as described in the header of this file
#  Parameters: None
generateScriptManage(){

    # Define templates file and require ember.js
    echo "define('app/templates/templates', ['ember'], function() {" > $OUT_PATH_MANAGE

    # Return a function to be called when the app needs to load the templates
    echo "  return function (callback) {" >> $OUT_PATH_MANAGE

    # Make sure the script doesn't run when JS_BUILD is true
    echo "    if (!JS_BUILD) {" >> $OUT_PATH_MANAGE

    # Require all hbs files
    echo "      require([" >> $OUT_PATH_MANAGE

    FILE_COUNT=`eval ls -l $TEMPLATES_DIR_MANAGE | grep .hbs | wc -l | tr -d ' '`
    i=0
    for f in $TEMPLATES_DIR_MANAGE"/"*.hbs
    do
        i=$((i + 1))
        echo -ne "\rGenerating require parameters ($i/$FILE_COUNT)"
        echo "        'text!app/templates/""$(basename $f)""'," >> $OUT_PATH_MANAGE
    done

    echo -ne "\rGenerating require parameters ($FILE_COUNT/$FILE_COUNT) DONE"

    # Generate template compilation statements
    echo ""
    echo "      ], function () {" >> $OUT_PATH_MANAGE

    i=0
    for f in $TEMPLATES_DIR_MANAGE"/"*.hbs
    do
        i=$((i + 1))
        echo -ne "\rGenerating compilation statements ($i/$FILE_COUNT)"
        filename=$(basename "$f")
        filename="${filename%.*}"
        var="Ember.TEMPLATES['$filename']"
        value="Ember.HTMLBars.compile(arguments[$((i-1))]);"
        echo "        $var = $value" >> $OUT_PATH_MANAGE
    done

    # Terminate script
    echo "        callback();
      });
      return;
    }" >> $OUT_PATH_MANAGE

    echo -ne "\rGenerating compilation statements ($FILE_COUNT/$FILE_COUNT) DONE"
    echo ""
}

generateScriptAccount(){

    # Define templates file and require ember.js
    echo "define('app/templates/templates', ['ember'], function() {" > $OUT_PATH_ACCOUNT

    # Return a function to be called when the app needs to load the templates
    echo "  return function (callback) {" >> $OUT_PATH_ACCOUNT

    # Make sure the script doesn't run when JS_BUILD is true
    echo "    if (!JS_BUILD) {" >> $OUT_PATH_ACCOUNT

    # Require all hbs files
    echo "      require([" >> $OUT_PATH_ACCOUNT

    FILE_COUNT=`eval ls -l $TEMPLATES_DIR_ACCOUNT | grep .hbs | wc -l | tr -d ' '`
    i=0
    for f in $TEMPLATES_DIR_ACCOUNT"/"*.hbs
    do
        i=$((i + 1))
        echo -ne "\rGenerating require parameters ($i/$FILE_COUNT)"
        echo "        'text!app/templates/""$(basename $f)""'," >> $OUT_PATH_ACCOUNT
    done

    echo -ne "\rGenerating require parameters ($FILE_COUNT/$FILE_COUNT) DONE"

    # Generate template compilation statements
    echo ""
    echo "      ], function () {" >> $OUT_PATH_ACCOUNT

    i=0
    for f in $TEMPLATES_DIR_ACCOUNT"/"*.hbs
    do
        i=$((i + 1))
        echo -ne "\rGenerating compilation statements ($i/$FILE_COUNT)"
        filename=$(basename "$f")
        filename="${filename%.*}"
        var="Ember.TEMPLATES['$filename']"
        value="Ember.HTMLBars.compile(arguments[$((i-1))]);"
        echo "        $var = $value" >> $OUT_PATH_ACCOUNT
    done

    # Terminate script
    echo "        callback();
      });
      return;
    }" >> $OUT_PATH_ACCOUNT

    echo -ne "\rGenerating compilation statements ($FILE_COUNT/$FILE_COUNT) DONE"
    echo ""
}


################################################################################
#  Function: compileTemplates
#  Description: Implements step 2, as described in the header of this file
#  Parameters: None
compileTemplates(){
    grunt
    cat src/mist/core/static/account/js/app/templates/templates_new.js >> src/mist/core/static/account/js/app/templates/templates.js
    rm src/mist/core/static/account/js/app/templates/templates_new.js
    cat src/mist/core/static/manage/js/app/templates/templates_new.js >> src/mist/core/static/manage/js/app/templates/templates.js
    rm src/mist/core/static/manage/js/app/templates/templates_new.js
    echo -ne "\rCompiling templates ($FILE_COUNT/$FILE_COUNT) DONE"
    echo ""
}


finish() {

    # Terminate file
    echo "    callback();
      }
    });" >> $OUT_PATH_MANAGE
    echo "    callback();
    }
    });" >> $OUT_PATH_ACCOUNT
}


main(){
    setupPaths $@
    generateScriptManage $@
    generateScriptAccount $@
    compileTemplates $@
    finish $@
}


main $@
