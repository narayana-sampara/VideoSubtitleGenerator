#!/bin/sh

# Apply database migrations
echo "Applying database migrations..."
python3 manage.py migrate

# Start the Gunicorn server
echo "Starting Gunicorn server..."
exec gunicorn --workers 2 --bind 0.0.0.0:8000 --timeout 120 subtitle_generator.wsgi:application