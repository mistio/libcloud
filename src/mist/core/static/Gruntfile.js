module.exports = function(grunt) {

	grunt.initConfig({
		pkg: grunt.file.readJSON('package.json'),
		emberTemplates: {
			compile: {
				files: {
					'account/js/app/templates/templates_new.js': 'account/js/app/templates/*.hbs'
				}
			}
		}
	});

	grunt.loadNpmTasks('grunt-ember-templates');

	grunt.registerTask('default', ['emberTemplates']);
};