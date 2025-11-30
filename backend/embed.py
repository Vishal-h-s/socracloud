import os
import sys
import json
import logging
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings # <--- CHANGED
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

KB_PATH = "knowledge_base.json"
DB_DIR = "chroma_db"
COLLECTION_NAME = "dsa_docs"

def load_model():
    """Loads the Ollama embedding model."""
    # We use nomic-embed-text because it is optimized for RAG
    model_name = "nomic-embed-text" 
    logger.info(f"Loading embedding model: {model_name}")
    
    try:
        # Base URL is usually localhost:11434 by default for Ollama
        return OllamaEmbeddings(model=model_name)
    except Exception as e:
        logger.error(f"Failed to load embedding model: {e}")
        sys.exit(1)

# ... (The rest of load_knowledge_base and main() remains EXACTLY the same)
def load_knowledge_base() -> list[dict]:
    if not os.path.exists(KB_PATH):
        logger.error(f"{KB_PATH} not found. Please run 'python ingest.py' first.")
        sys.exit(1)
    
    try:
        with open(KB_PATH, 'r', encoding='utf-8') as f:
            data = json.load(f)
        logger.info(f"Loaded {len(data)} documents from {KB_PATH}.")
        return data
    except Exception as e:
        logger.error(f"Failed to read or parse {KB_PATH}: {e}")
        sys.exit(1)

def main():
    if os.path.exists(DB_DIR) and os.listdir(DB_DIR):
        logger.info(f"Database already exists at {DB_DIR}. Delete this folder to rebuild.")
        return

    model = load_model()
    docs = load_knowledge_base()
    if not docs:
        logger.warning("No documents found in knowledge base. Exiting.")
        return

    texts = []
    metadatas = []

    for i, doc in enumerate(docs):
        text_to_embed = f"Problem: {doc.get('problem_title', '')}\n"
        text_to_embed += f"Description: {doc.get('problem_description', '')}\n"
        text_to_embed += f"Explanation: {doc.get('explanation', '')}"
        
        texts.append(text_to_embed)
        
        doc_metadata = doc.get('metadata', {})
        doc_metadata['problem_title'] = doc.get('problem_title', 'Unknown')
        doc_metadata['solution_code'] = doc.get('solution', {}).get('code', '')
        doc_metadata['solution_language'] = doc.get('solution', {}).get('language', 'unknown')
        doc_metadata['doc_id'] = doc.get('id', f'doc_{i}')
        
        metadatas.append(doc_metadata)

    if not texts:
        logger.warning("No text content found to embed. Exiting.")
        return

    logger.info(f"Creating new Chroma DB at {DB_DIR} with {len(texts)} documents...")
    try:
        vectordb = Chroma.from_texts(
            texts=texts,
            embedding=model,
            metadatas=metadatas,
            persist_directory=DB_DIR,
            collection_name=COLLECTION_NAME 
        )
        logger.info(f"Embeddings saved successfully at {DB_DIR}")
    except Exception as e:
        logger.error(f"Failed to create Chroma embeddings: {e}")
        logger.error("Ensure Ollama is running (ollama serve).")
        sys.exit(1)

if __name__ == "__main__":
    main()