import os
import chromadb
from chromadb.config import Settings
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings

import config

def get_embeddings():
    """Initializes the Ollama local embeddings."""
    print(f"Initializing local Ollama embeddings model: {config.OLLAMA_EMBEDDINGS_MODEL}")
    return OllamaEmbeddings(
        model=config.OLLAMA_EMBEDDINGS_MODEL,
        base_url=config.OLLAMA_BASE_URL
    )

def get_vector_store(collection_name="multimodal_docs"):
    """Returns a configured LangChain Chroma store wrapper with a specific collection."""
    embeddings = get_embeddings()
    
    vault_path = os.environ.get("VAULT_PATH", "./ingest_vault")
    persist_directory = os.path.join(vault_path, "vector_store")
    
    # Ensure directory exists
    os.makedirs(persist_directory, exist_ok=True)
    
    # Disable telemetry to ensure 100% offline functionality
    client = chromadb.PersistentClient(
        path=persist_directory,
        settings=Settings(anonymized_telemetry=False)
    )
    
    vector_store = Chroma(
        client=client,
        collection_name=collection_name,
        embedding_function=embeddings,
    )
    return vector_store
