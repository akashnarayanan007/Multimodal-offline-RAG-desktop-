import os
import datetime
from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from database import get_vector_store
import config

from parsers import parse_pdf, parse_docx, parse_audio, parse_image

VAULT_DIR = "./ingest_vault"

def get_parser(file_extension: str):
    """Routes the file extension to the appropriate parser."""
    ext = file_extension.lower()
    if ext == ".pdf":
        return parse_pdf
    elif ext == ".docx":
        return parse_docx
    elif ext in [".mp3", ".wav", ".m4a"]:
        return parse_audio
    elif ext in [".png", ".jpg", ".jpeg"]:
        return parse_image
    else:
        return None

def process_file(file_path: str, vector_store) -> None:
    print(f"\nProcessing: {file_path}")
    ext = Path(file_path).suffix
    parser = get_parser(ext)
    
    if not parser:
        print(f"No parser available for {ext}. Skipping {file_path}.")
        return

    text_content = parser(file_path)
    if not text_content:
        print(f"No text extracted from {file_path}.")
        return

    # Text splitting
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.CHUNK_SIZE,
        chunk_overlap=config.CHUNK_OVERLAP,
    )
    chunks = text_splitter.split_text(text_content)
    
    # Create LangChain Document objects with metadata
    docs = []
    timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
    for chunk in chunks:
        doc = Document(
            page_content=chunk,
            metadata={
                "source_file": os.path.basename(file_path),
                "file_type": ext,
                "ingestion_timestamp": timestamp
            }
        )
        docs.append(doc)

    if docs:
        print(f"Adding {len(docs)} chunks to pgvector...")
        vector_store.add_documents(docs)
        print("Success.")

def main():
    if not os.path.exists(VAULT_DIR):
        os.makedirs(VAULT_DIR)
        print(f"Created '{VAULT_DIR}' directory. Please drop your files there and run again.")
        return

    try:
        vector_store = get_vector_store()
    except Exception as e:
        print(f"Could not initialize vector store. Error: {e}")
        return

    files_found = False
    for root, _, files in os.walk(VAULT_DIR):
        for file in files:
            files_found = True
            file_path = os.path.join(root, file)
            process_file(file_path, vector_store)
            
    if not files_found:
        print(f"No files found in '{VAULT_DIR}'.")
    else:
        print("\nIngestion complete!")

if __name__ == "__main__":
    main()
