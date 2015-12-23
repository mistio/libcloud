#!/bin/sh

celery worker -A mist.core.tasks -n celery@localhost -l WARNING
