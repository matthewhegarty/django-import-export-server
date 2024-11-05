#!/bin/bash

# Starts a celery worker process

set -o errexit

echo "starting local celery worker..."
# running >1 with concurrency can cause memory issues
celery --workdir /home/app/server/ --app=django_tasks.backends.celery.app worker --loglevel=DEBUG \
  --without-mingle --concurrency 1 --pool=solo
