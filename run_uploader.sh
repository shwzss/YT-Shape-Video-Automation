#!/bin/bash
# Script to run YouTube hourly uploader (auto mode)

echo "Starting YouTube Hourly Video Uploader (Auto Mode)..."
echo ""
echo "This will upload a video every hour automatically."
echo "To stop the uploader, press Ctrl+C"
echo ""

# Navigate to script directory
cd "$(dirname "$0")"

# Run the Python script
python3 youtube_hourly_auto.py
