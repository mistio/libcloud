#!/bin/bash -x

# GLOBALS
WORKSPACE=$WORKSPACE
PUSH="false"
TIME_NOW=`date +"%s"`
STATIC_FILES_CHANGED="false"
MIST_JS_ACCOUNT="src/mist/core/static/account/build/mist.js"
MIST_JS_MANAGE="src/mist/core/static/manage/build/mist.js"
js_build_account="src/mist/core/static/account/build/mist-$TIME_NOW.js"
js_build_manage="src/mist/core/static/manage/build/mist-$TIME_NOW.js"


function parseArgs {

    while [ $# -gt 0 ]
    do
        # Check for explicit workspace dir
        if [ -d $1 ]
        then
            WORKSPACE=$1
        # Check for push argument
        elif [ "$1" == "--push" ]
        then
            PUSH="true"
        else
            echo "Invalid parameter: $1"
            exit -1
        fi
        shift
    done
}

function checkDependencies {
    command -v node
    if [ $? == 1 ]; then
        echo "Node is required! Cannot find node package"
        exit 1
    fi

    command -v ember-precompile
    if [ $? == 1 ]; then
        echo "ember-precompile is required!"
        echo ">>> npm install -g ember-precompile"
        exit 1
    fi

}

function updateRepo {

    cd $WORKSPACE

    # When not using the --push parameter,
    # the user wants to locally build mist.io
    # Running git pull will ruin local changes
    if [ "$PUSH" == "true" ]
    then
        git pull
    fi
}

function prepareRJS {

    cd $WORKSPACE

    # Make a folder to build r.js
    mkdir -p r
    cd r

    # Clone r.js repo if it doesn't exist
    if [ -d r.js ]
    then
        echo "r.js already cloned"
    else
        git clone https://github.com/jrburke/r.js
    fi

    # Build r.js file
    cd r.js
    node dist.js
}

function buildHTML {

    cd $WORKSPACE
    ./src/mist/core/scripts/hcomp.sh manage
    ./src/mist/core/scripts/hcomp.sh account
}

function buildJS {

    cd $WORKSPACE

    # ACCOUNT mist.js
    config_file="src/mist/core/static/account/app.build.js"
    node r/r.js/r.js -o $config_file out=$js_build_account

    # Check if it changed
    diff $js_build_account $MIST_JS_ACCOUNT
    if [ $? == 0 ]
    then
        # It didn't change
        rm $js_build_account
    else
        # It changed
        mv $js_build_account $MIST_JS_ACCOUNT
        STATIC_FILES_CHANGED="true"
    fi

    # MANAGE mist.js
    config_file="src/mist/core/static/manage/app.build.js"
    node r/r.js/r.js -o $config_file out=$js_build_manage

    # Check if it changed
    diff $js_build_manage $MIST_JS_MANAGE
    if [ $? == 0 ]
    then
        # It didn't change
        rm $js_build_manage
    else
        # It changed
        mv $js_build_manage $MIST_JS_MANAGE
        STATIC_FILES_CHANGED="true"
    fi
}

function exitIfNothingChanged {
    if [ "$STATIC_FILES_CHANGED" == "false" ]
    then
        exit 0
    fi
}

function commitChanges {

    if [ "$PUSH" == "true" ]
    then
        cd $WORKSPACE

        # ACCOUNT
        # Remove changed js files from git
        js_files=`ls -1tr src/mist/core/static/account/build/mist-*`
        for x in $js_files
        do
          git rm -f $x
        done

        cd src/mist/core/static/account/build
        # Make a timestamped links to build files
        ln -sf mist.js mist-${TIME_NOW}.js
        cd -


        git add $js_build_account


        # MANAGE
        # Remove changed js files from git
        js_files=`ls -1tr src/mist/core/static/manage/build/mist-*`
        for x in $js_files
        do
          git rm -f $x
        done

        cd src/mist/core/static/manage/build
        # Make a timestamped links to build files
        ln -sf mist.js mist-${TIME_NOW}.js
        cd -

        git add $js_build_manage


        # Check if there is anything to commit
        git status | grep mist\.
        ret=$?
        echo "ret = $ret"
        if [ x$ret = x'0' ]
        then

            #ACCOUNT
            account_pt="src/mist/core/templates/account.pt"

            # Replace html references of mist.js
            sed -i -e s%\.\./build/mist.*%\.\./build/mist-$TIME_NOW\"%g  $account_pt

            #MANAGE
            manage_pt="src/mist/core/templates/manage.pt"

            # Replace html references of mist.js
            sed -i -e s%\.\./build/mist.*%\.\./build/mist-$TIME_NOW\"%g $manage_pt


            git commit -a -m "Automated build of mist.js & mist.css "
            BRANCH=`git branch | awk '/\*/ { print $2; }'`

            git push -u origin ${BRANCH}
        else
            echo "Already committed"
            git stash
        fi
    fi
}

function main {
    checkDependencies
    parseArgs $@
    if [ ! -d "$WORKSPACE" ]; then
        WORKSPACE=`pwd`
    fi
    updateRepo
    prepareRJS
    buildHTML
    buildJS
    exitIfNothingChanged
    commitChanges
}

main $@