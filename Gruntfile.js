module.exports = function(grunt) {

	grunt.initConfig({
		pkg: grunt.file.readJSON('package.json'),
		emberTemplates: {
			compile: {
				options: {
					templateName: function(sourceFile) {
						return sourceFile.split('/').slice(-1).pop();
					}
				},
				files: {
					'src/mist/core/static/account/js/app/templates/templates_new.js': 'src/mist/core/static/account/js/app/templates/*.hbs',
					'src/mist/core/static/manage/js/app/templates/templates_new.js': 'src/mist/core/static/manage/js/app/templates/*.hbs'
				}
			}
		},
		bower_concat: {
			all: {
				dest: 'src/mist/core/static/vendor.js',
				bowerOptions: {
					relative: false
				}
			}
		}
	});

	grunt.loadNpmTasks('grunt-ember-templates');
	grunt.loadNpmTasks('grunt-bower-concat');

	grunt.registerTask('default', ['bower_concat:all', 'emberTemplates']);
};
