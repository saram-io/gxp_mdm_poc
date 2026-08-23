#!/bin/bash
echo "=== GxP MDM POC ==="
echo "1. Starting FastAPI MDM API on http://localhost:8000"
echo "2. UI at file://$(pwd)/ui/index.html (needs API running)"
echo ""
echo "Installing deps..."
pip install -q -r requirements.txt

echo ""
echo "Running API..."
echo "Open http://localhost:8000/docs for Swagger"
echo "Then open ui/index.html in browser"
uvicorn src.api.main:app --reload --port 8000
