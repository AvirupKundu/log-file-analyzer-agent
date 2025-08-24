#!/bin/bash
# SCE Log Analysis System Startup Script
# This script starts all components of the SCE log analysis system

echo "🚀 Starting SCE Log Analysis System..."

# Check if Docker is available
if command -v docker-compose &> /dev/null; then
    echo "📦 Using Docker Compose deployment..."

    # Start services with Docker Compose
    docker-compose up -d

    echo "⏳ Waiting for services to start..."
    sleep 10

    # Initialize vector database
    echo "🔍 Initializing vector database..."
    docker-compose exec backend python initialize_vector_database.py

    echo "✅ System started successfully!"
    echo "🌐 Frontend: http://localhost:8501"
    echo "🔌 Backend API: http://localhost:5000"
    echo "🗄️ Vector DB: http://localhost:8000"

else
    echo "🐍 Using local Python deployment..."

    # Check if virtual environment exists
    if [ ! -d "venv" ]; then
        echo "Creating virtual environment..."
        python3 -m venv venv
    fi

    # Activate virtual environment
    source venv/bin/activate

    # Install dependencies
    echo "📦 Installing dependencies..."
    pip install -r requirements.txt

    # Start Chroma vector database (if not running)
    echo "🗄️ Starting Chroma database..."
    if ! pgrep -f "chroma run" > /dev/null; then
        nohup chroma run --path ./chroma_data --host localhost --port 8000 > chroma.log 2>&1 &
        echo "Chroma started on port 8000"
        sleep 5
    fi

    # Initialize vector database
    echo "🔍 Initializing vector database..."
    python initialize_vector_database.py

    # Start Flask backend
    echo "🔌 Starting Flask backend..."
    nohup python sce_log_analysis_backend.py > backend.log 2>&1 &
    echo "Backend started on port 5000"
    sleep 3

    # Start Streamlit frontend
    echo "🌐 Starting Streamlit dashboard..."
    streamlit run sce_log_analysis_dashboard.py --server.port 8501
fi
