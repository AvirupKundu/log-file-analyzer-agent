# Create requirements.txt file
requirements_content = '''# SCE Log Analysis System Requirements
# Core framework dependencies
flask
streamlit
pandas
numpy

# AI and ML dependencies
openai
sentence-transformers
transformers
torch
tiktoken

# Vector database
chromadb

# API and web dependencies
requests
flask-cors
plotly
altair

# Utility dependencies
python-dotenv
pyyaml
python-dateutil

# Development and testing
pytest
black
flake8
mypy

# Additional utilities
tqdm
scipy
scikit-learn
'''

with open('requirements.txt', 'w') as f:
    f.write(requirements_content)

# Create environment configuration file
env_config = '''# SCE Log Analysis System Environment Configuration
# Copy this to .env and configure with your actual values

# Azure OpenAI Configuration
AZURE_OPENAI_ENDPOINT=your-azure-openai-endpoint-here
AZURE_OPENAI_API_KEY=your-azure-api-key-here  
AZURE_OPENAI_API_VERSION=2024-07-01-preview
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4
AZURE_OPENAI_EMBEDDING_DEPLOYMENT=text-embedding-ada-002

# Ollama Configuration
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2:3b

# Chroma Vector Database Configuration
CHROMA_HOST=localhost
CHROMA_PORT=8000
CHROMA_COLLECTION_NAME=sce_log_analysis

# Application Configuration
MAX_TOKENS=1000
TEMPERATURE=0.3
CHUNK_SIZE=500
CHUNK_OVERLAP=50
PORT=5000
DEBUG=False

# Logging Configuration
LOG_LEVEL=INFO
LOG_FILE=sce_log_analysis.log
'''

with open('.env.example', 'w') as f:
    f.write(env_config)

# Create Docker configuration
dockerfile_content = '''# SCE Log Analysis System Dockerfile
FROM python:3.12-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \\
    gcc \\
    g++ \\
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create logs directory
RUN mkdir -p logs

# Expose ports
EXPOSE 5000 8501

# Set environment variables
ENV PYTHONPATH=/app
ENV FLASK_APP=sce_log_analysis_backend.py

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \\
    CMD curl -f http://localhost:5000/health || exit 1

# Default command (can be overridden)
CMD ["python", "sce_log_analysis_backend.py"]
'''

with open('Dockerfile', 'w') as f:
    f.write(dockerfile_content)

# Create docker-compose configuration
compose_content = '''version: '3.8'

services:
  # Chroma Vector Database
  chroma:
    image: chromadb/chroma:latest
    ports:
      - "8000:8000"
    volumes:
      - chroma_data:/chroma/chroma
    environment:
      - CHROMA_SERVER_CORS_ALLOW_ORIGINS=["*"]
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/api/v1/heartbeat"]
      interval: 30s
      timeout: 10s
      retries: 3

  # Flask Backend API
  backend:
    build: .
    ports:
      - "5000:5000"
    environment:
      - CHROMA_HOST=chroma
      - CHROMA_PORT=8000
      - PORT=5000
    volumes:
      - ./logs:/app/logs
      - ./.env:/app/.env
    depends_on:
      - chroma
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:5000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
    restart: unless-stopped

  # Streamlit Frontend Dashboard
  frontend:
    build: .
    command: streamlit run sce_log_analysis_dashboard.py --server.port=8501 --server.address=0.0.0.0
    ports:
      - "8501:8501"
    environment:
      - BACKEND_URL=http://backend:5000
    depends_on:
      - backend
    restart: unless-stopped

volumes:
  chroma_data:
    driver: local
'''

with open('docker-compose.yml', 'w') as f:
    f.write(compose_content)

print("Created configuration files:")
print("- requirements.txt")
print("- .env.example") 
print("- Dockerfile")
print("- docker-compose.yml")