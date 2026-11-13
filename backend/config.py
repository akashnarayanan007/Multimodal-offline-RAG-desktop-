import os
from dotenv import load_dotenv

load_dotenv()

# Database connection configuration
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "rag_db")

DB_CONNECTION_STRING = f"postgresql+psycopg://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Text chunking settings
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150

# Model configurations
OLLAMA_LLM_MODEL = "qwen2.5:7b"
OLLAMA_VISION_MODEL = "moondream:latest"
OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_EMBEDDINGS_MODEL = "nomic-embed-text"
EMBEDDINGS_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
