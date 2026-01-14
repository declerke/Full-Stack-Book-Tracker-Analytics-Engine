#!/bin/bash

echo "🚀 Starting Book Tracker development servers..."

if [[ -z "$VIRTUAL_ENV" ]]; then
    echo "⚠️  Warning: Virtual environment not activated"
    echo "    Run: source .venv/bin/activate"
    exit 1
fi

if ! pg_isready -q; then
    echo "⚠️  PostgreSQL is not running"
    echo "    Start it with: brew services start postgresql  (macOS)"
    echo "    or: sudo systemctl start postgresql  (Linux)"
    exit 1
fi

echo "📊 Checking database..."
python scripts/init_db.py

echo "🔥 Starting FastAPI server..."
uvicorn app.main:app --reload --port 8000 &
API_PID=$!

sleep 3

echo "📊 Starting Streamlit dashboard..."
streamlit run dashboard/app.py &
DASH_PID=$!

echo ""
echo "✅ Development servers running:"
echo "    API:        http://localhost:8000"
echo "    API Docs:  http://localhost:8000/docs"
echo "    Dashboard: http://localhost:8501"
echo ""
echo "Press Ctrl+C to stop all servers"

trap "kill $API_PID $DASH_PID" INT

wait $API_PID $DASH_PID
