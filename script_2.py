# Create the Flask backend API with Azure OpenAI and Ollama integration
backend_code = '''
"""
SCE Log Analysis Backend API
Flask backend with Azure OpenAI and Ollama LLM integration
Includes guardrails, vector database, and comprehensive error handling
"""

import os
import json
import logging
import traceback
from datetime import datetime
from typing import Dict, List, Any, Optional, Union
import pandas as pd
from flask import Flask, request, jsonify, Response
from flask_cors import CORS
import chromadb
from chromadb.config import Settings
import requests
import openai
from openai import AzureOpenAI
import tiktoken
import numpy as np
from sentence_transformers import SentenceTransformer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

class SCELogAnalysisConfig:
    """Configuration management for SCE Log Analysis System"""
    
    def __init__(self):
        try:
            # Azure OpenAI Configuration
            self.azure_endpoint = os.getenv('AZURE_OPENAI_ENDPOINT', 'your-endpoint-here')
            self.azure_api_key = os.getenv('AZURE_OPENAI_API_KEY', 'your-api-key-here')
            self.azure_api_version = os.getenv('AZURE_OPENAI_API_VERSION', '2024-07-01-preview')
            self.azure_deployment_name = os.getenv('AZURE_OPENAI_DEPLOYMENT_NAME', 'gpt-4')
            self.azure_embedding_deployment = os.getenv('AZURE_OPENAI_EMBEDDING_DEPLOYMENT', 'text-embedding-ada-002')
            
            # Ollama Configuration  
            self.ollama_base_url = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
            self.ollama_model = os.getenv('OLLAMA_MODEL', 'llama3.2:3b')
            
            # Chroma Configuration
            self.chroma_host = os.getenv('CHROMA_HOST', 'localhost')
            self.chroma_port = int(os.getenv('CHROMA_PORT', '8000'))
            self.chroma_collection_name = os.getenv('CHROMA_COLLECTION_NAME', 'sce_log_analysis')
            
            # Application Configuration
            self.max_tokens = int(os.getenv('MAX_TOKENS', '1000'))
            self.temperature = float(os.getenv('TEMPERATURE', '0.3'))
            self.chunk_size = int(os.getenv('CHUNK_SIZE', '500'))
            self.chunk_overlap = int(os.getenv('CHUNK_OVERLAP', '50'))
            
            logger.info("Configuration initialized successfully")
            
        except Exception as e:
            logger.error(f"Configuration initialization failed: {str(e)}")
            raise

class LogAnalysisGuardrails:
    """Guardrails implementation for SCE Log Analysis System"""
    
    def __init__(self):
        self.forbidden_topics = [
            "personal information", "passwords", "financial data",
            "unrelated queries", "non-log analysis", "general chat",
            "politics", "religion", "entertainment"
        ]
        
        self.allowed_domains = [
            "log analysis", "power systems", "electrical utilities", 
            "SCADA", "power generation", "distribution", "maintenance",
            "alarms", "incidents", "troubleshooting", "performance monitoring"
        ]
    
    def validate_input(self, user_input: str) -> Dict[str, Any]:
        """Validate user input against guardrails"""
        try:
            input_lower = user_input.lower()
            
            # Check for forbidden topics
            for topic in self.forbidden_topics:
                if topic in input_lower:
                    return {
                        "valid": False,
                        "reason": f"Query contains forbidden topic: {topic}",
                        "suggestion": "Please ask questions related to log analysis and power system operations only."
                    }
            
            # Check for log analysis keywords
            log_keywords = [
                "log", "alarm", "error", "warning", "critical", "info",
                "scada", "power", "voltage", "current", "transformer",
                "generator", "feeder", "outage", "maintenance", "fault",
                "analyze", "classify", "troubleshoot", "diagnose"
            ]
            
            has_log_keywords = any(keyword in input_lower for keyword in log_keywords)
            
            if not has_log_keywords:
                return {
                    "valid": False,
                    "reason": "Query does not appear to be related to log analysis",
                    "suggestion": "Please ask questions about log analysis, power system events, or utility operations."
                }
            
            return {"valid": True, "reason": "Input passes validation"}
            
        except Exception as e:
            logger.error(f"Input validation error: {str(e)}")
            return {
                "valid": False,
                "reason": f"Validation error: {str(e)}",
                "suggestion": "Please try again with a valid log analysis query."
            }
    
    def validate_output(self, llm_output: str) -> Dict[str, Any]:
        """Validate LLM output for appropriateness"""
        try:
            if not llm_output or len(llm_output.strip()) < 10:
                return {
                    "valid": False,
                    "reason": "Output too short or empty"
                }
            
            # Check for hallucination indicators
            hallucination_flags = [
                "I don't have access to", "I cannot see the actual",
                "As an AI", "I'm not able to access real"
            ]
            
            output_lower = llm_output.lower()
            for flag in hallucination_flags:
                if flag.lower() in output_lower:
                    return {
                        "valid": False,
                        "reason": "Potential hallucination detected"
                    }
            
            return {"valid": True, "reason": "Output passes validation"}
            
        except Exception as e:
            logger.error(f"Output validation error: {str(e)}")
            return {"valid": False, "reason": f"Validation error: {str(e)}"}

class ChromaVectorDatabase:
    """Chroma vector database manager for log analysis embeddings"""
    
    def __init__(self, config: SCELogAnalysisConfig):
        try:
            self.config = config
            self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
            
            # Initialize Chroma client
            self.client = chromadb.HttpClient(
                host=config.chroma_host,
                port=config.chroma_port,
                settings=Settings(
                    chroma_api_impl="rest",
                    chroma_server_host=config.chroma_host,
                    chroma_server_http_port=config.chroma_port
                )
            )
            
            # Get or create collection
            self.collection = self.client.get_or_create_collection(
                name=config.chroma_collection_name,
                metadata={"description": "SCE Log Analysis Training Data"}
            )
            
            logger.info("Chroma vector database initialized successfully")
            
        except Exception as e:
            logger.error(f"Chroma initialization failed: {str(e)}")
            raise
    
    def add_documents(self, documents: List[Dict[str, Any]]) -> bool:
        """Add documents to vector database"""
        try:
            texts = []
            metadatas = []
            ids = []
            
            for i, doc in enumerate(documents):
                if isinstance(doc, dict):
                    text = doc.get('input', '') + " " + doc.get('output', '')
                    metadata = {
                        'category': doc.get('category', 'unknown'),
                        'domain': doc.get('metadata', {}).get('domain', 'utility_log_analysis'),
                        'timestamp': datetime.now().isoformat()
                    }
                else:
                    text = str(doc)
                    metadata = {'timestamp': datetime.now().isoformat()}
                
                texts.append(text)
                metadatas.append(metadata)
                ids.append(f"doc_{i}_{datetime.now().timestamp()}")
            
            # Generate embeddings
            embeddings = self.embedding_model.encode(texts).tolist()
            
            # Add to collection
            self.collection.add(
                documents=texts,
                metadatas=metadatas,
                ids=ids,
                embeddings=embeddings
            )
            
            logger.info(f"Added {len(documents)} documents to vector database")
            return True
            
        except Exception as e:
            logger.error(f"Error adding documents to vector database: {str(e)}")
            return False
    
    def similarity_search(self, query: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """Perform similarity search in vector database"""
        try:
            # Generate query embedding
            query_embedding = self.embedding_model.encode([query]).tolist()[0]
            
            # Search in collection
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results,
                include=['documents', 'metadatas', 'distances']
            )
            
            # Format results
            formatted_results = []
            if results['documents'] and len(results['documents']) > 0:
                for i in range(len(results['documents'][0])):
                    formatted_results.append({
                        'document': results['documents'][0][i],
                        'metadata': results['metadatas'][0][i],
                        'distance': results['distances'][0][i] if results['distances'] else None
                    })
            
            return formatted_results
            
        except Exception as e:
            logger.error(f"Similarity search error: {str(e)}")
            return []

class LLMServiceManager:
    """Manages Azure OpenAI and Ollama LLM services"""
    
    def __init__(self, config: SCELogAnalysisConfig):
        self.config = config
        self.azure_client = None
        self.initialize_azure_client()
    
    def initialize_azure_client(self):
        """Initialize Azure OpenAI client"""
        try:
            self.azure_client = AzureOpenAI(
                api_key=self.config.azure_api_key,
                api_version=self.config.azure_api_version,
                azure_endpoint=self.config.azure_endpoint
            )
            logger.info("Azure OpenAI client initialized successfully")
        except Exception as e:
            logger.error(f"Azure OpenAI initialization failed: {str(e)}")
    
    def call_azure_openai(self, messages: List[Dict[str, str]]) -> Dict[str, Any]:
        """Call Azure OpenAI API"""
        try:
            if not self.azure_client:
                raise Exception("Azure OpenAI client not initialized")
            
            response = self.azure_client.chat.completions.create(
                model=self.config.azure_deployment_name,
                messages=messages,
                max_tokens=self.config.max_tokens,
                temperature=self.config.temperature
            )
            
            return {
                "success": True,
                "response": response.choices[0].message.content,
                "usage": {
                    "prompt_tokens": response.usage.prompt_tokens,
                    "completion_tokens": response.usage.completion_tokens,
                    "total_tokens": response.usage.total_tokens
                }
            }
            
        except Exception as e:
            logger.error(f"Azure OpenAI API call failed: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "response": None
            }
    
    def call_ollama(self, prompt: str) -> Dict[str, Any]:
        """Call Ollama API"""
        try:
            url = f"{self.config.ollama_base_url}/api/generate"
            
            data = {
                "model": self.config.ollama_model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": self.config.temperature,
                    "num_predict": self.config.max_tokens
                }
            }
            
            response = requests.post(url, json=data, timeout=60)
            response.raise_for_status()
            
            result = response.json()
            
            return {
                "success": True,
                "response": result.get("response", ""),
                "model": result.get("model", self.config.ollama_model)
            }
            
        except Exception as e:
            logger.error(f"Ollama API call failed: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "response": None
            }

class SCELogAnalysisEngine:
    """Main log analysis engine"""
    
    def __init__(self):
        try:
            self.config = SCELogAnalysisConfig()
            self.guardrails = LogAnalysisGuardrails()
            self.vector_db = ChromaVectorDatabase(self.config)
            self.llm_manager = LLMServiceManager(self.config)
            self.load_training_data()
            logger.info("SCE Log Analysis Engine initialized successfully")
            
        except Exception as e:
            logger.error(f"Engine initialization failed: {str(e)}")
            raise
    
    def load_training_data(self):
        """Load training data into vector database"""
        try:
            # Load training dataset
            with open('utility_log_analysis_training_dataset.json', 'r') as f:
                training_data = json.load(f)
            
            # Add to vector database
            self.vector_db.add_documents(training_data)
            logger.info(f"Loaded {len(training_data)} training examples")
            
        except FileNotFoundError:
            logger.warning("Training dataset file not found, continuing without pre-loaded data")
        except Exception as e:
            logger.error(f"Error loading training data: {str(e)}")
    
    def analyze_log(self, log_content: str, llm_service: str = "azure") -> Dict[str, Any]:
        """Analyze log content with specified LLM service"""
        try:
            # Validate input with guardrails
            validation = self.guardrails.validate_input(log_content)
            if not validation["valid"]:
                return {
                    "success": False,
                    "error": validation["reason"],
                    "suggestion": validation["suggestion"]
                }
            
            # Get similar examples from vector database
            similar_examples = self.vector_db.similarity_search(log_content, n_results=3)
            
            # Build context from similar examples
            context = "\\n\\n".join([
                f"Similar example: {example['document'][:200]}..."
                for example in similar_examples[:2]
            ])
            
            # Create prompt for LLM
            system_prompt = """You are a specialized log analysis expert for Southern California Edison (SCE).
            Your role is to analyze power system logs, identify issues, classify problems, and provide actionable recommendations.
            
            Focus only on:
            - Log classification and analysis
            - Power system troubleshooting  
            - Equipment diagnostics
            - Maintenance recommendations
            - Safety and operational guidance
            
            Provide structured responses with:
            - Issue classification
            - Severity assessment
            - Root cause analysis
            - Recommended actions
            - Potential impact assessment
            """
            
            user_prompt = f"""Analyze this utility system log entry and provide detailed insights:
            
            Log Entry: {log_content}
            
            Context from similar cases:
            {context}
            
            Please provide a comprehensive analysis including classification, severity, recommendations, and potential impact."""
            
            # Call appropriate LLM service
            if llm_service.lower() == "azure":
                messages = [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ]
                llm_response = self.llm_manager.call_azure_openai(messages)
            else:  # Ollama
                full_prompt = f"{system_prompt}\\n\\n{user_prompt}"
                llm_response = self.llm_manager.call_ollama(full_prompt)
            
            if not llm_response["success"]:
                return {
                    "success": False,
                    "error": f"LLM service error: {llm_response['error']}"
                }
            
            # Validate output with guardrails
            output_validation = self.guardrails.validate_output(llm_response["response"])
            if not output_validation["valid"]:
                return {
                    "success": False,
                    "error": f"Output validation failed: {output_validation['reason']}"
                }
            
            return {
                "success": True,
                "analysis": llm_response["response"],
                "service_used": llm_service,
                "similar_examples_count": len(similar_examples),
                "usage": llm_response.get("usage"),
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Log analysis failed: {str(e)}")
            return {
                "success": False,
                "error": f"Analysis error: {str(e)}"
            }

# Initialize the engine
try:
    analysis_engine = SCELogAnalysisEngine()
except Exception as e:
    logger.critical(f"Failed to initialize analysis engine: {str(e)}")
    analysis_engine = None

# API Endpoints

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    try:
        return jsonify({
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "engine_status": "initialized" if analysis_engine else "failed"
        })
    except Exception as e:
        return jsonify({"status": "unhealthy", "error": str(e)}), 500

@app.route('/analyze', methods=['POST'])
def analyze_log_endpoint():
    """Main log analysis endpoint"""
    try:
        if not analysis_engine:
            return jsonify({"error": "Analysis engine not initialized"}), 500
        
        data = request.get_json()
        if not data or 'log_content' not in data:
            return jsonify({"error": "Missing log_content in request"}), 400
        
        log_content = data['log_content']
        llm_service = data.get('llm_service', 'azure')
        
        # Perform analysis
        result = analysis_engine.analyze_log(log_content, llm_service)
        
        if result["success"]:
            return jsonify(result)
        else:
            return jsonify(result), 400
            
    except Exception as e:
        logger.error(f"Analysis endpoint error: {str(e)}")
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

@app.route('/upload_logs', methods=['POST'])
def upload_logs_endpoint():
    """Upload and analyze multiple log files"""
    try:
        if not analysis_engine:
            return jsonify({"error": "Analysis engine not initialized"}), 500
        
        if 'file' not in request.files:
            return jsonify({"error": "No file uploaded"}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({"error": "No file selected"}), 400
        
        # Read file content based on type
        filename = file.filename.lower()
        
        if filename.endswith('.csv'):
            df = pd.read_csv(file)
            logs_data = df.to_dict('records')
        elif filename.endswith('.json'):
            logs_data = json.load(file)
        else:
            # Assume text file with one log per line
            content = file.read().decode('utf-8')
            logs_data = [{"message": line.strip()} for line in content.split('\\n') if line.strip()]
        
        # Analyze each log entry
        results = []
        llm_service = request.form.get('llm_service', 'azure')
        
        for i, log_entry in enumerate(logs_data[:10]):  # Limit to 10 entries for demo
            if isinstance(log_entry, dict):
                log_content = log_entry.get('message', str(log_entry))
            else:
                log_content = str(log_entry)
            
            analysis_result = analysis_engine.analyze_log(log_content, llm_service)
            results.append({
                "log_index": i,
                "log_content": log_content[:200] + "..." if len(log_content) > 200 else log_content,
                "analysis": analysis_result
            })
        
        return jsonify({
            "success": True,
            "total_logs": len(logs_data),
            "analyzed_logs": len(results),
            "results": results,
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Upload logs endpoint error: {str(e)}")
        return jsonify({"error": f"Upload processing error: {str(e)}"}), 500

@app.route('/metrics', methods=['GET'])
def get_metrics():
    """Get system metrics and statistics"""
    try:
        # This would typically fetch from a metrics store
        # For now, return mock metrics
        metrics = {
            "total_analyses": 150,
            "successful_analyses": 142,
            "error_rate": "5.3%",
            "avg_response_time": "2.3s",
            "most_common_issues": [
                {"type": "Temperature Alerts", "count": 25},
                {"type": "Communication Failures", "count": 18},
                {"type": "Load Imbalances", "count": 15}
            ],
            "system_health": {
                "azure_openai": "healthy",
                "ollama": "healthy", 
                "vector_db": "healthy"
            },
            "timestamp": datetime.now().isoformat()
        }
        
        return jsonify(metrics)
        
    except Exception as e:
        logger.error(f"Metrics endpoint error: {str(e)}")
        return jsonify({"error": f"Metrics error: {str(e)}"}), 500

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    debug_mode = os.getenv('DEBUG', 'False').lower() == 'true'
    
    logger.info(f"Starting SCE Log Analysis Backend on port {port}")
    app.run(host='0.0.0.0', port=port, debug=debug_mode)
'''

# Save the backend code
with open('sce_log_analysis_backend.py', 'w') as f:
    f.write(backend_code)

print("Created SCE Log Analysis Backend: sce_log_analysis_backend.py")