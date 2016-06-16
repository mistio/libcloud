module.exports = function(grunt) {
    var timestamp = Math.floor(Date.now() / 1000);
    grunt.initConfig({
        pkg: grunt.file.readJSON('package.json'),
        emberTemplates: {
            compile: {
                options: {
                    amd: false,
                    templateName: function(sourceFile) {
                        return sourceFile.split('/').slice(-1).pop();
                    },
                    templateCompilerPath: './bower_components/ember/ember-template-compiler.js',
                    handlebarsPath: 'node_modules/handlebars/dist/handlebars.js'
                },
                files: {
                    'dist/templates.js': 'src/mist.io/src/mist/io/static/js/app/templates/*.hbs',
                    'dist/templates_account.js': 'src/mist/core/static/account/js/app/templates/*.hbs',
                    'dist/templates_manage.js': 'src/mist/core/static/manage/js/app/templates/*.hbs',
                }
            }
        },
        requirejs: {
            mistjs: {
                options: {
                    name: 'app',
                    baseUrl: 'src/mist.io/src/mist/io/static/js',
                    mainConfigFile: 'src/mist.io/src/mist/io/static/js/app.js',
                    out: 'dist/mist.js'
                }
            },
            mistcss: {
                options: {
                    cssIn: 'src/mist.io/src/mist/io/static/main.css',
                    out: 'dist/mist.css',
                    optimizeCss: 'standard'
                }
            },
            mistmanagejs: {
                options: {
                    name: 'app',
                    baseUrl: 'src/mist/core/static/manage/js',
                    mainConfigFile: 'src/mist/core/static/manage/js/app.js',
                    out: 'dist/mist_manage.js'
                }
            },
            mistaccountjs: {
                options: {
                    name: 'app',
                    baseUrl: 'src/mist/core/static/account/js',
                    mainConfigFile: 'src/mist/core/static/account/js/app.js',
                    out: 'dist/mist_account.js'
                }
            }
        },
        symlink: {
            dist: {
                target: '../../../../../../dist/',
                link: 'src/mist.io/src/mist/io/static/dist',
                type: 'dir',
                options: {
                    overwrite: true,
                    force: true
                }
            },
            dist_core: {
                target: '../../../../dist/',
                link: 'src/mist/core/static/dist',
                type: 'dir',
                options: {
                    overwrite: true,
                    force: true
                }
            },
            jquery: {
                target: '../bower_components/jquery/dist/',
                link: 'dist/jquery',
                type: 'dir',
                options: {
                    overwrite: true,
                    force: true
                }
            },
            jquery_validation: {
                target: '../bower_components/jquery-validation/dist/',
                link: 'dist/jquery-validation',
                type: 'dir',
                options: {
                    overwrite: true,
                    force: true
                }
            },
            jqm: {
                target: '../bower_components/jquery-mobile-bower/',
                link: 'dist/jqm',
                options: {
                    overwrite: true,
                    force: true
                }
            },
            ember: {
                target: '../bower_components/ember/',
                link: 'dist/ember',
                options: {
                    overwrite: true,
                    force: true
                }
            },
            requirejs: {
                target: '../bower_components/requirejs/',
                link: 'dist/requirejs',
                options: {
                    overwrite: true,
                    force: true
                }
            },
            requirejs_text: {
                target: '../bower_components/requirejs-text/',
                link: 'dist/requirejs-text',
                options: {
                    overwrite: true,
                    force: true
                }
            },
            sockjs: {
                target: '../bower_components/sockjs-client/dist',
                link: 'dist/sockjs',
                options: {
                    overwrite: true,
                    force: true
                }
            },
            md5: {
                target: '../bower_components/md5/',
                link: 'dist/md5',
                options: {
                    overwrite: true,
                    force: true
                }
            },
            d3: {
                target: '../bower_components/d3/',
                link: 'dist/d3',
                options: {
                    overwrite: true,
                    force: true
                }
            },
            c3: {
                target: '../bower_components/c3/',
                link: 'dist/c3',
                options: {
                    overwrite: true,
                    force: true
                }
            },
            term: {
                target: '../bower_components/term.js/',
                link: 'dist/term.js',
                options: {
                    overwrite: true,
                    force: true
                }
            },
            yamljs: {
                target: '../node_modules/yamljs/',
                link: 'dist/yamljs',
                options: {
                    overwrite: true,
                    force: true
                }
            },
            animate: {
                target: '../bower_components/animate.css/',
                link: 'dist/animate.css',
                options: {
                    overwrite: true,
                    force: true
                }
            },
            materialize: {
                target: '../bower_components/Materialize/',
                link: 'dist/Materialize',
                options: {
                    overwrite: true,
                    force: true
                }
            },
            wow: {
                target: '../bower_components/wow/dist',
                link: 'dist/wow',
                options: {
                    overwrite: true,
                    force: true
                }
            },
            font_awesome: {
                target: '../bower_components/font-awesome/',
                link: 'dist/font-awesome',
                type: 'dir',
                options: {
                    overwrite: true,
                    force: true
                }
            },
            masonry: {
                target: '../bower_components/masonry/',
                link: 'dist/masonry',
                options: {
                    overwrite: true,
                    force: true
                }
            },
            swagger: {
                target: '../bower_components/swagger-ui/dist',
                link: 'dist/swagger',
                options: {
                    overwrite: true,
                    force: true
                }
            },
            imagesloaded: {
                target: '../bower_components/imagesloaded/',
                link: 'dist/imagesloaded',
                options: {
                    overwrite: true,
                    force: true
                }
            },
            typed: {
                target: '../bower_components/typed.js/dist/',
                link: 'dist/typed',
                options: {
                    overwrite: true,
                    force: true
                }
            },
            images: {
                target: '../src/mist.io/src/mist/io/static/images',
                link: 'dist/images',
                type: 'dir',
                options: {
                    overwrite: true,
                    force: true
                }
            },
            core_images: {
                target: '../src/mist/core/static/images',
                link: 'dist/core_images',
                type: 'dir',
                options: {
                    overwrite: true,
                    force: true
                }
            },
            fonts: {
                target: '../src/mist.io/src/mist/io/static/fonts',
                link: 'dist/fonts',
                type: 'dir',
                options: {
                    overwrite: true,
                    force: true
                }
            },
            states: {
                target: '../src/mist.io/src/mist/io/static/states',
                link: 'dist/states',
                type: 'dir',
                options: {
                    overwrite: true,
                    force: true
                }
            },
            common: {
                target: '../src/mist.io/src/mist/io/static/js/common.js',
                link: 'dist/common.js',
                options: {
                    overwrite: true,
                    force: true
                }
            },
            multiplex: {
                target: '../src/mist.io/src/mist/io/static/js/multiplex.js',
                link: 'dist/multiplex.js',
                options: {
                    overwrite: true,
                    force: true
                }
            },
            mistjs: {
                target: 'dist/mist.js',
                link: 'dist/mist' + timestamp + '.js'
            },
            mistcss: {
                target: 'dist/mist.css',
                link: 'dist/mist' + timestamp + '.css'
            },
            managejs: {
                target: 'dist/mist_manage.js',
                link: 'dist/mist_manage' + timestamp + '.js'
            },
            accountjs: {
                target: 'dist/mist_account.js',
                link: 'dist/mist_account' + timestamp + '.js'
            },
            landingjs: {
                target: 'dist/landing.min.js',
                link: 'dist/landing' + timestamp + '.min.js'
            },
            landingcss: {
                target: 'dist/landing.min.css',
                link: 'dist/landing' + timestamp + '.min.css'
            }
        },
        'string-replace': {
            version: {
                files: {
                    'settings.py': 'settings.py'
                },
                options: {
                    replacements: [{
                        pattern: /LAST_BUILD = .*/,
                        replacement: 'LAST_BUILD = ' + timestamp
                    }]
                }
            }
        },

        shell: {
            options: {
                stderr: false
            },
            target: {
                command: 'grep ^SECRET settings.py > /dev/null && echo "SECRET already configured" || echo "SECRET = \\"`xxd -p -l 16 /dev/urandom`\\"" >> settings.py'
            }
        },

        // Landing Page Tasks
        cssmin: {
            options: {
                shorthandCompacting: false,
                roundingPrecision: -1,
                rebase: true,
                relativeTo: 'dist/'
            },
            target: {
                files: {
                    'dist/landing.min.css': [
                        'dist/animate.css/animate.min.css',
                        'dist/Materialize/dist/css/materialize.min.css',
                        'dist/font-awesome/css/font-awesome.min.css',
                        'src/mist/core/static/landing.css'
                    ]
                }
            }
        },
        uglify: {
            dist: {
                files: {
                    'dist/landing.min.js': ['src/mist/core/static/landing.js']
                }
            }
        },
        concat: {
            js: {
                files: {
                    'dist/landing.min.js': [
                        'dist/jquery/jquery.min.js',
                        'dist/jquery-validation/jquery.validate.min.js',
                        'dist/wow/wow.min.js',
                        'dist/Materialize/dist/js/materialize.min.js',
                        'dist/masonry/dist/masonry.pkgd.min.js',
                        'dist/imagesloaded/imagesloaded.pkgd.min.js',
                        'dist/typed/typed.min.js',
                        'dist/landing.min.js'
                    ]
                }
            }
        }
    });

    grunt.loadNpmTasks('grunt-ember-templates');
    grunt.loadNpmTasks('grunt-bower-concat');
    grunt.loadNpmTasks('grunt-contrib-requirejs');
    grunt.loadNpmTasks('grunt-symbolic-link');
    grunt.loadNpmTasks('grunt-string-replace');
    grunt.loadNpmTasks('grunt-contrib-concat');
    grunt.loadNpmTasks('grunt-contrib-uglify');
    grunt.loadNpmTasks('grunt-contrib-cssmin');
    grunt.loadNpmTasks('grunt-shell');

    grunt.registerTask('default', [
        'emberTemplates',
        'symlink:dist',
        'symlink:dist_core',
        'symlink:jquery',
        'symlink:jquery_validation',
        'symlink:jqm',
        'symlink:ember',
        'symlink:requirejs',
        'symlink:requirejs_text',
        'symlink:sockjs',
        'symlink:md5',
        'symlink:d3',
        'symlink:c3',
        'symlink:term',
        'symlink:materialize',
        'symlink:animate',
        'symlink:wow',
        'symlink:font_awesome',
        'symlink:masonry',
        'symlink:imagesloaded',
        'symlink:typed',
        'symlink:images',
        'symlink:core_images',
        'symlink:fonts',
        'symlink:states',
        'symlink:common',
        'symlink:multiplex',
        'symlink:yamljs',
        'symlink:swagger']);

    grunt.registerTask('all', [
        'emberTemplates',
        'symlink:dist',
        'symlink:dist_core',
        'symlink:jquery',
        'symlink:jquery_validation',
        'symlink:jqm',
        'symlink:ember',
        'symlink:requirejs',
        'symlink:requirejs_text',
        'symlink:sockjs',
        'symlink:md5',
        'symlink:d3',
        'symlink:c3',
        'symlink:term',
        'symlink:materialize',
        'symlink:animate',
        'symlink:wow',
        'symlink:font_awesome',
        'symlink:masonry',
        'symlink:imagesloaded',
        'symlink:typed',
        'symlink:images',
        'symlink:core_images',
        'symlink:fonts',
        'symlink:states',
        'symlink:common',
        'symlink:multiplex',
        'symlink:yamljs',
        'symlink:swagger',
        'cssmin',
        'uglify:dist',
        'concat:js',
        'requirejs',
        'symlink:mistjs',
        'symlink:mistcss',
        'symlink:managejs',
        'symlink:accountjs',
        'symlink:landingjs',
        'symlink:landingcss',
        'string-replace',
        'shell'
    ]);
    grunt.registerTask('landing', ['cssmin', 'uglify:dist', 'concat:js', 'symlink:landingjs', 'symlink:landingcss']);
};
