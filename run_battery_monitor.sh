#!/bin/bash

# Battery Full Alarm Service
# Monitors battery and speaks alert when full

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

# Activate virtual environment
source .venv/bin/activate

# Set Python path
export PYTHONPATH="$SCRIPT_DIR:$PYTHONPATH"

# Create log directory if needed
mkdir -p ~/Library/Logs

# Run the battery monitor
echo "$(date): Starting battery monitor..." >> ~/Library/Logs/batteryfullalarm.log

# Run the monitor and capture output
python battery_alarm.py 2>&1 | tee -a ~/Library/Logs/batteryfullalarm.log

echo "$(date): Battery monitor completed" >> ~/Library/Logs/batteryfullalarm.log