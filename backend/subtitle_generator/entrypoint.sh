#!/bin/sh

# Apply database migrations
echo "Applying database migrations..."
python3 manage.py migrate --noinput

# Repair known schema drift only when intentionally running the legacy SQLite DB.
if [ "$DATABASE_ENGINE" = "sqlite" ] || [ "$DATABASE_ENGINE" = "sqlite3" ]; then
  echo "Checking legacy SQLite video schema..."
  python3 manage.py repair_video_schema
fi

# Start the ASGI server for HTTP and WebSocket traffic
echo "Starting Daphne server..."
exec daphne -b 0.0.0.0 -p 8000 subtitle_generator.asgi:application
