# Create vector database initialization script
vector_db_script = '''
"""
SCE Vector Database Initialization Script
Sets up Chroma vector database with training data and embeddings
"""

import os
import json
import logging
from typing import List, Dict, Any
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SCEVectorDBInitializer:
    """Initialize and populate Chroma vector database for SCE log analysis"""
    
    def __init__(self):
        try:
            # Configuration
            self.chroma_host = os.getenv('CHROMA_HOST', 'localhost')
            self.chroma_port = int(os.getenv('CHROMA_PORT', '8000'))
            self.collection_name = os.getenv('CHROMA_COLLECTION_NAME', 'sce_log_analysis')
            
            # Initialize embedding model
            self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
            
            # Initialize Chroma client
            self.client = chromadb.HttpClient(
                host=self.chroma_host,
                port=self.chroma_port,
                settings=Settings(
                    chroma_api_impl="rest",
                    chroma_server_host=self.chroma_host,
                    chroma_server_http_port=self.chroma_port
                )
            )
            
            logger.info("Vector database initializer created successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize vector database: {str(e)}")
            raise
    
    def create_collection(self, reset_if_exists: bool = False) -> bool:
        """Create or get collection for log analysis data"""
        try:
            if reset_if_exists:
                # Delete existing collection if it exists
                try:
                    self.client.delete_collection(name=self.collection_name)
                    logger.info(f"Deleted existing collection: {self.collection_name}")
                except Exception:
                    pass  # Collection might not exist
            
            # Create or get collection
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={
                    "description": "SCE Log Analysis Training Data and Examples",
                    "created_at": datetime.now().isoformat(),
                    "embedding_model": "all-MiniLM-L6-v2",
                    "version": "1.0"
                }
            )
            
            logger.info(f"Collection '{self.collection_name}' created/retrieved successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to create collection: {str(e)}")
            return False
    
    def load_training_data(self, file_path: str = 'utility_log_analysis_training_dataset.json') -> List[Dict[str, Any]]:
        """Load training data from JSON file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            logger.info(f"Loaded {len(data)} training examples from {file_path}")
            return data
            
        except FileNotFoundError:
            logger.warning(f"Training data file not found: {file_path}")
            return []
        except Exception as e:
            logger.error(f"Error loading training data: {str(e)}")
            return []
    
    def load_sample_logs(self) -> List[Dict[str, Any]]:
        """Load sample log files for additional context"""
        sample_data = []
        
        log_files = [
            'sample_scada_logs.json',
            'sample_generation_logs.json', 
            'sample_distribution_logs.json'
        ]
        
        for file_path in log_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    logs = json.load(f)
                
                # Convert log entries to training format
                for log in logs[:50]:  # Limit to 50 per file for demo
                    sample_data.append({
                        'input': f"Analyze this log entry: {log.get('message', str(log))}",
                        'output': f"Log classification and analysis for: {log.get('severity', 'INFO')} level event",
                        'category': 'Sample Log Analysis',
                        'metadata': {
                            'source_file': file_path,
                            'log_type': file_path.replace('sample_', '').replace('.json', ''),
                            'severity': log.get('severity', 'INFO'),
                            'component': log.get('component', log.get('unit', log.get('feeder', 'UNKNOWN')))
                        }
                    })
                
                logger.info(f"Loaded sample logs from {file_path}")
                
            except Exception as e:
                logger.warning(f"Could not load sample logs from {file_path}: {str(e)}")
        
        return sample_data
    
    def chunk_text(self, text: str, max_length: int = 500, overlap: int = 50) -> List[str]:
        """Split text into overlapping chunks for better embedding"""
        if len(text) <= max_length:
            return [text]
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + max_length
            if end >= len(text):
                chunks.append(text[start:])
                break
            
            # Find a good break point (sentence end, period, etc.)
            break_point = text.rfind('.', start, end)
            if break_point == -1:
                break_point = text.rfind(' ', start, end)
            if break_point == -1:
                break_point = end
            
            chunks.append(text[start:break_point])
            start = break_point - overlap if break_point > overlap else break_point
        
        return chunks
    
    def populate_database(self, training_data: List[Dict[str, Any]], sample_data: List[Dict[str, Any]] = None) -> bool:
        """Populate vector database with training and sample data"""
        try:
            all_data = training_data.copy()
            if sample_data:
                all_data.extend(sample_data)
            
            if not all_data:
                logger.warning("No data to populate database")
                return False
            
            documents = []
            metadatas = []
            ids = []
            
            for i, item in enumerate(all_data):
                # Create combined text for embedding
                input_text = item.get('input', '')
                output_text = item.get('output', '')
                combined_text = f"Query: {input_text}\\n\\nResponse: {output_text}"
                
                # Chunk long texts
                chunks = self.chunk_text(combined_text)
                
                for j, chunk in enumerate(chunks):
                    documents.append(chunk)
                    
                    metadata = {
                        'category': item.get('category', 'unknown'),
                        'source': item.get('metadata', {}).get('source_file', 'training_data'),
                        'chunk_index': j,
                        'total_chunks': len(chunks),
                        'timestamp': datetime.now().isoformat()
                    }
                    
                    # Add specific metadata if available
                    if 'metadata' in item and isinstance(item['metadata'], dict):
                        metadata.update(item['metadata'])
                    
                    metadatas.append(metadata)
                    ids.append(f"doc_{i}_{j}_{datetime.now().timestamp()}")
            
            # Generate embeddings in batches
            batch_size = 100
            total_docs = len(documents)
            
            logger.info(f"Generating embeddings for {total_docs} document chunks...")
            
            for batch_start in range(0, total_docs, batch_size):
                batch_end = min(batch_start + batch_size, total_docs)
                
                batch_docs = documents[batch_start:batch_end]
                batch_metadata = metadatas[batch_start:batch_end]
                batch_ids = ids[batch_start:batch_end]
                
                # Generate embeddings for this batch
                batch_embeddings = self.embedding_model.encode(batch_docs).tolist()
                
                # Add to collection
                self.collection.add(
                    documents=batch_docs,
                    metadatas=batch_metadata,
                    ids=batch_ids,
                    embeddings=batch_embeddings
                )
                
                logger.info(f"Added batch {batch_start//batch_size + 1}/{(total_docs-1)//batch_size + 1}")
            
            logger.info(f"Successfully populated database with {total_docs} document chunks")
            return True
            
        except Exception as e:
            logger.error(f"Failed to populate database: {str(e)}")
            return False
    
    def verify_database(self) -> Dict[str, Any]:
        """Verify database setup and test query functionality"""
        try:
            # Get collection info
            collection_count = self.collection.count()
            
            # Test query
            test_query = "transformer temperature error"
            test_results = self.collection.query(
                query_texts=[test_query],
                n_results=3,
                include=['documents', 'metadatas', 'distances']
            )
            
            verification_info = {
                'collection_name': self.collection_name,
                'total_documents': collection_count,
                'test_query': test_query,
                'test_results_count': len(test_results['documents'][0]) if test_results['documents'] else 0,
                'status': 'healthy' if collection_count > 0 else 'empty',
                'timestamp': datetime.now().isoformat()
            }
            
            logger.info(f"Database verification complete: {verification_info}")
            return verification_info
            
        except Exception as e:
            logger.error(f"Database verification failed: {str(e)}")
            return {'status': 'error', 'error': str(e)}

def main():
    """Main initialization function"""
    try:
        logger.info("Starting SCE Vector Database initialization...")
        
        # Initialize database
        initializer = SCEVectorDBInitializer()
        
        # Create collection
        if not initializer.create_collection(reset_if_exists=True):
            logger.error("Failed to create collection")
            return False
        
        # Load training data
        training_data = initializer.load_training_data()
        sample_data = initializer.load_sample_logs()
        
        if not training_data and not sample_data:
            logger.error("No training or sample data available")
            return False
        
        # Populate database
        if not initializer.populate_database(training_data, sample_data):
            logger.error("Failed to populate database")
            return False
        
        # Verify setup
        verification_info = initializer.verify_database()
        
        if verification_info.get('status') == 'healthy':
            logger.info("✅ Vector database initialization completed successfully!")
            logger.info(f"   - Collection: {verification_info['collection_name']}")
            logger.info(f"   - Documents: {verification_info['total_documents']}")
            return True
        else:
            logger.error("❌ Database verification failed")
            return False
            
    except Exception as e:
        logger.error(f"Initialization failed: {str(e)}")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
'''

with open('initialize_vector_database.py', 'w') as f:
    f.write(vector_db_script)

print("Created vector database initialization script: initialize_vector_database.py")