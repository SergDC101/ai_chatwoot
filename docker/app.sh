#!/bin/bash

printenv

#alembic upgrade head
#
#python -m script.add_user_to_database

gunicorn src.main:app  --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind=0.0.0.0:3002