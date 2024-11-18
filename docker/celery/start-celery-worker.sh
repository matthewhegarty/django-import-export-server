#!/bin/bash

# Starts a celery worker process

set -o errexit

echo "starting local celery worker..."
celery --workdir /home/app/server/ --app=django_tasks.backends.celery.app worker --loglevel=DEBUG \
  --without-mingle --concurrency 1 --pool=solo
