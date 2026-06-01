#!/bin/bash

# Battery Full Alarm Service
# Monitors battery and speaks alert when full

cd "/Users/jitjames/Downloads/vibes/batteryfullalarm"

# Activate virtual environment
source .venv/bin/activate

# Set Python path
export PYTHONPATH="/Users/jitjames/Downloads/vibes/batteryfullalarm:$PYTHONPATH"

# Create log directory if needed
mkdir -p ~/Library/Logs

# Run the battery monitor
echo "$(date): Starting battery monitor..." >> ~/Library/Logs/batteryfullalarm.log

# Run the monitor and capture output
python battery_alarm.py 2>&1 | tee -a ~/Library/Logs/batteryfullalarm.log

echo "$(date): Battery monitor completed" >> ~/Library/Logs/batteryfullalarm.log