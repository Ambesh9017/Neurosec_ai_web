#!/bin/bash
# Script to download and setup sample data for NeuroSec AI

echo "📥 Downloading sample data files..."

# Create sample data directory
mkdir -p ./sample_data

# Download from public folder
curl -o ./sample_data/sample-logs.json http://localhost:3000/sample-logs.json
curl -o ./sample_data/sample-logs.csv http://localhost:3000/sample-logs.csv
curl -o ./sample_data/sample-events.json http://localhost:3000/sample-events.json
curl -o ./sample_data/sample-eeg.csv http://localhost:3000/sample-eeg.csv

echo "✅ Sample data downloaded to ./sample_data/"
echo ""
echo "📋 Files downloaded:"
echo "  - sample-logs.json    (6 incidents)"
echo "  - sample-logs.csv     (14 security events)"
echo "  - sample-events.json  (detailed event JSON)"
echo "  - sample-eeg.csv      (EEG cognitive data)"
echo ""
echo "🚀 You can now upload these files to the dashboard!"
