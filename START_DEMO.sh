#!/usr/bin/env bash
set -e
echo "Starting TaskPulse 3-Microservice Demo App (DB :5103, Backend :5102, Frontend :5101)..."
python3 demo_taskpulse_app/services/db_service/app.py &
python3 demo_taskpulse_app/services/backend_api/app.py &
python3 demo_taskpulse_app/services/frontend_web/app.py &
echo "Starting InfraPilot v3.0.0 Production Control Plane on http://127.0.0.1:8000 ..."
cd infrapilot && PYTHONPATH=. uvicorn infrapilot.server:app --host 0.0.0.0 --port 8000
