# SCE Log Analysis System

🔧 **AI-Powered Log Analysis Dashboard for Southern California Edison**

A comprehensive log analysis system built with Flask backend, Streamlit frontend, and advanced AI capabilities for power system operations.

## 🌟 Features

### Core Capabilities
- **Multi-format Log Processing**: Supports CSV, JSON, TXT, and LOG files
- **Dual AI Models**: Azure OpenAI GPT-4 and Ollama Llama 3.2 integration
- **Vector Database**: Chroma DB for intelligent similarity search
- **Advanced Guardrails**: Ensures responses are relevant to log analysis only
- **Professional Dashboard**: Real-time metrics and interactive visualizations
- **Scalable Architecture**: Production-ready with Docker support

### Specialized Features
- **SCADA Log Analysis**: Power system specific log interpretation
- **Root Cause Analysis**: Advanced troubleshooting recommendations
- **Performance Monitoring**: Real-time system health tracking
- **Security Assessment**: Automated security implication analysis
- **Predictive Maintenance**: Equipment failure prediction and scheduling

## 🚀 Quick Start

### Option 1: Docker Deployment (Recommended)

```bash
# Clone and setup
git clone <repository-url>
cd sce-log-analysis-system

# Configure environment
cp .env.example .env
# Edit .env with your API keys and settings

# Start all services
./start_system.sh

# Access applications
# Frontend Dashboard: http://localhost:8501
# Backend API: http://localhost:5000
# Vector Database: http://localhost:8000
```

### Option 2: Local Development

```bash
# Create virtual environment
python -m venv .venv
source ./.venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env file with your configuration

# Start Chroma database
chroma run --path ./chroma_data --host localhost --port 8000 &

# Initialize vector database
python initialize_vector_database.py

# Start backend API
python sce_log_analysis_backend.py &

# Start frontend dashboard
streamlit run sce_log_analysis_dashboard.py
```

## 📁 Project Structure

```
sce-log-analysis-system/
├── 📄 sce_log_analysis_backend.py      # Flask API backend
├── 📄 sce_log_analysis_dashboard.py    # Streamlit frontend
├── 📄 initialize_vector_database.py    # Vector DB setup
├── 📊 sample_scada_logs.json          # Sample SCADA logs
├── 📊 sample_generation_logs.json     # Sample generation logs
├── 📊 sample_distribution_logs.json   # Sample distribution logs
├── 🤖 utility_log_analysis_training_dataset.json  # Training data
├── ⚙️ requirements.txt                 # Python dependencies
├── 🐳 Dockerfile                       # Container configuration
├── 🐳 docker-compose.yml              # Multi-service orchestration
├── 🔧 .env.example                     # Environment configuration
├── 🚀 start_system.sh                 # System startup script
├── 🛑 stop_system.sh                  # System shutdown script
└── 📚 README.md                       # This file
```

## ⚙️ Configuration

### Environment Variables

Create a `.env` file with the following configuration:

```bash
# Azure OpenAI Configuration
AZURE_OPENAI_ENDPOINT=your-azure-endpoint
AZURE_OPENAI_API_KEY=your-api-key
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4

# Ollama Configuration
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2:3b

# Vector Database
CHROMA_HOST=localhost
CHROMA_PORT=8000

# Application Settings
MAX_TOKENS=1000
TEMPERATURE=0.3
DEBUG=False
```

### Model Setup

#### Azure OpenAI Setup
1. Create Azure OpenAI resource
2. Deploy GPT-4 and text-embedding-ada-002 models
3. Configure API keys and endpoints

#### Ollama Setup
```bash
# Install Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# Pull required models
ollama pull llama3.2:3b
ollama pull llama3.2:1b
```

## 🔧 API Documentation

### Backend Endpoints

#### Health Check
```http
GET /health
```
Returns system health status.

#### Log Analysis
```http
POST /analyze
Content-Type: application/json

{
  "log_content": "2024-01-15 14:23:45 ERROR TRANSFORMER_T1 Temperature warning: 115.2 °C",
  "llm_service": "azure"
}
```

#### Batch Log Upload
```http
POST /upload_logs
Content-Type: multipart/form-data

file: <log_file>
llm_service: azure
```

#### System Metrics
```http
GET /metrics
```
Returns performance and usage metrics.

## 📊 Sample Data

The system includes comprehensive sample data:

### SCADA Logs (200 entries)
- Transformer temperature alerts
- RTU communication failures
- Voltage level monitoring
- Protective relay operations

### Generation Logs (150 entries)
- Generator output monitoring
- Turbine efficiency tracking
- Steam pressure alerts
- Unit trip events

### Distribution Logs (180 entries)
- Feeder outage detection
- Load imbalance warnings
- Circuit breaker operations
- Service restoration events

## 🛡️ Guardrails Implementation

The system implements comprehensive guardrails to ensure:
- **Topic Restriction**: Only log analysis and power system queries
- **Output Validation**: Prevents hallucination and inappropriate responses
- **Input Sanitization**: Validates and cleans user inputs
- **Security Measures**: Protects against prompt injection attacks

## 🔍 Advanced Features

### Vector Database Integration
- Semantic similarity search across historical logs
- Context-aware responses using training data
- Automated embedding generation and storage

### Multi-Model Support
- **Azure OpenAI**: Production-grade GPT-4 integration
- **Ollama**: Local Llama 3.2 deployment
- **Dynamic Switching**: Choose models based on requirements

### Professional Dashboard
- Real-time system health monitoring
- Interactive log analysis interface
- Comprehensive metrics and analytics
- Professional SCE-branded UI

## 🧪 Testing

### Running Tests
```bash
# Install test dependencies
pip install pytest pytest-cov

# Run tests
pytest tests/ -v --cov=src
```

### Manual Testing
1. Upload sample log files through the dashboard
2. Test single log entry analysis
3. Verify model switching (Azure/Ollama)
4. Check metrics and system health

## 📈 Production Deployment

### Docker Production Setup
```bash
# Production docker-compose
docker-compose -f docker-compose.prod.yml up -d

# Scale services
docker-compose up --scale backend=3
```

### Performance Optimization
- Use Redis for caching frequent queries
- Implement connection pooling
- Configure load balancing for multiple backends
- Set up monitoring with Prometheus/Grafana

## 🔧 Troubleshooting

### Common Issues

#### Backend Won't Start
- Check Azure OpenAI credentials in `.env`
- Verify Chroma database is running
- Check port availability (5000)

#### Frontend Connection Issues
- Ensure backend is running on port 5000
- Check firewall settings
- Verify CORS configuration

#### Vector Database Issues
- Restart Chroma service
- Re-run `initialize_vector_database.py`
- Check disk space for database storage

### Logs and Debugging
```bash
# Backend logs
tail -f backend.log

# Chroma logs
tail -f chroma.log

# Docker logs
docker-compose logs -f backend
```

## 📝 Development

### Code Style
- Use Black for code formatting: `black .`
- Run linting: `flake8 .`
- Type checking: `mypy .`

### Contributing
1. Fork the repository
2. Create feature branch: `git checkout -b feature-name`
3. Commit changes: `git commit -m "Add feature"`
4. Push branch: `git push origin feature-name`
5. Submit pull request

## 🏢 Enterprise Features

### Security
- API key management and rotation
- Audit logging for all operations
- Role-based access control
- Data encryption at rest and in transit

### Scalability
- Horizontal scaling with Docker Swarm/Kubernetes
- Database sharding for large datasets
- Caching layer for improved performance
- Load balancing and failover

### Compliance
- SOX compliance for financial reporting
- NERC CIP compliance for critical infrastructure
- Audit trails and reporting capabilities
- Data retention and archival policies

## 📞 Support

For technical support or questions:
- 📧 Email: support@sce-log-analysis.com
- 📞 Phone: 1-800-SCE-LOGS
- 🌐 Documentation: https://docs.sce-log-analysis.com
- 🐛 Issues: GitHub Issues page

## 📄 License

This project is proprietary software developed for Southern California Edison. All rights reserved.

---

**Built with ❤️ for Southern California Edison**  
*Empowering reliable power delivery through intelligent log analysis*
