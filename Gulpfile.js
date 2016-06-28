var gulp = require('gulp');
var watch = require('gulp-watch');
var batch = require('gulp-batch');
var shell = require('gulp-shell')

gulp.task('reload', shell.task('docker ps  &> /dev/null && echo || eval $(docker-machine env default) && docker exec `docker ps -f ancestor=gcr.io/mist-ops/fullstack --format "{{.ID}}"` /usr/bin/pkill -USR2 -f serve.py'));

gulp.task('watch', function () {
    watch('src/mist.io/app/elements/*', batch(function (events, done) {
        gulp.start('build', done);
    }));
    watch('src/mist.io/app/elements/*/*', batch(function (events, done) {
        gulp.start('reload', done);
    }));
});
