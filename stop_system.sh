#!/bin/bash
# SCE Log Analysis System Shutdown Script

echo "🛑 Shutting down SCE Log Analysis System..."

if command -v docker-compose &> /dev/null && [ -f "docker-compose.yml" ]; then
    echo "📦 Stopping Docker services..."
    docker-compose down
else
    echo "🐍 Stopping local services..."

    # Kill Streamlit processes
    pkill -f "streamlit run"

    # Kill Flask processes
    pkill -f "sce_log_analysis_backend.py"

    # Kill Chroma processes
    pkill -f "chroma run"

    echo "🧹 Cleaning up..."
    rm -f *.log
fi

echo "✅ System shutdown complete!"
