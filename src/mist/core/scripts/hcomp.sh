#########################################################################################
#
#	Generates a script that loads and compiles all templates
#   when the application starts up (only when JS_BUILD equals to
#   false)
#
#   Then compiles the same templates so that they be used w/o
#   client compilation (when JS_BUILD equals to true)
#
#   Needs ember-precompile:
#   https://github.com/gabrielgrant/node-ember-precompile
#
#########################################################################################



#########################################################################################
# Set up
##



# Navigate to mist.core directory
cd `pwd | sed 's%mist.core.*%mist.core%g'`

TEMPLATES_DIR=""

if [ "$1" ]
then
    if [ "$1" == "io" ]
    then
        TEMPLATES_DIR="src/mist.io/src/mist/io/static/js/app/templates"
    elif [ "$1" == "manage" ]
    then
        TEMPLATES_DIR="src/mist/core/static/manage/js/app/templates"
    elif [ "$1" == "account" ]
    then
        TEMPLATES_DIR="src/mist/core/static/account/js/app/templates"
    else
        if [ -d "$1" ]
        then
            TEMPLATES_DIR="$1"
        else
            echo "First parameter should be : io, account, manage or a valid directory"
            exit
        fi
    fi
fi


BUILD_PATH="$TEMPLATES_DIR""/templates.js"
FILE_COUNT=`eval ls -l $TEMPLATES_DIR | grep .html | wc -l | tr -d ' '`



#########################################################################################
# Generate javascript for client template compilation
##

echo "Generating script..."




echo "define('app/templates/templates', ['ember'], function() {

if (!JS_BUILD) {
  require([" > $BUILD_PATH


for f in $TEMPLATES_DIR"/"*.html
do
    echo "    'text!app/templates/""$(basename $f)""'," >> $BUILD_PATH
done

echo "    'ember'],
  function() {" >> $BUILD_PATH


i=0
for f in $TEMPLATES_DIR"/"*.html
do
	filename=$(basename "$f")
	filename="${filename%.*}"
    echo "    Ember.TEMPLATES['""$filename""/html'] = Ember.Handlebars.compile(arguments[""$i""]);" >> $BUILD_PATH

    i=$((i + 1))
done

echo "
    Ember.run.next(function() {
      initialize();
    });
  });
  return;
}

" >> $BUILD_PATH



#########################################################################################
# Compile templates
##

echo "Compiling templates..."

i=0
for f in $TEMPLATES_DIR"/"*.html
do
    ember-precompile "$f" >> $BUILD_PATH
done

echo "
Ember.run.next(function() {
  initialize();
});
});

" >> $BUILD_PATH

echo "Done"

