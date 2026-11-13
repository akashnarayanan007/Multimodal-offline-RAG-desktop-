import os
import datetime
from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
import config

from parsers import parse_pdf, parse_docx, parse_audio, parse_image, parse_pptx, parse_sheet, parse_video, parse_text

VAULT_DIR = "./ingest_vault"

# Parsers that return list[(text, metadata)] — "structured" parsers
STRUCTURED_EXT = {
    ".pdf": parse_pdf,
    ".pptx": parse_pptx,
    ".xlsx": parse_sheet,
    ".csv": parse_sheet,
    ".mp3": parse_audio,
    ".wav": parse_audio,
    ".m4a": parse_audio,
    ".mp4": parse_video,
    ".mov": parse_video,
    ".avi": parse_video,
    ".mkv": parse_video,
}
# Parsers that return a single flat string — get page-number metadata separately
FLAT_EXT = {
    ".docx": parse_docx,
    ".txt": parse_text,
    ".png": parse_image,
    ".jpg": parse_image,
    ".jpeg": parse_image,
}

def process_file(file_path: str, vector_store) -> None:
    ext = Path(file_path).suffix.lower()
    timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.CHUNK_SIZE, chunk_overlap=config.CHUNK_OVERLAP
    )
    docs = []

    if ext in STRUCTURED_EXT:
        units = STRUCTURED_EXT[ext](file_path)  # list[(text, extra_metadata)]
        if not units:
            print(f"No content extracted from {file_path}.")
            return
        for text, extra_meta in units:
            for chunk in text_splitter.split_text(text):
                meta = {
                    "source_file": os.path.basename(file_path),
                    "file_type": ext,
                    "ingestion_timestamp": timestamp,
                    **extra_meta,
                }
                docs.append(Document(page_content=chunk, metadata=meta))

    elif ext in FLAT_EXT:
        text_content = FLAT_EXT[ext](file_path)
        if not text_content:
            print(f"No text extracted from {file_path}.")
            return
        for chunk in text_splitter.split_text(text_content):
            docs.append(Document(page_content=chunk, metadata={
                "source_file": os.path.basename(file_path),
                "file_type": ext,
                "ingestion_timestamp": timestamp,
            }))
    else:
        print(f"No parser available for {ext}. Skipping {file_path}.")
        return

    if docs:
        print(f"Adding {len(docs)} chunks from {file_path}...")
        vector_store.add_documents(docs)
        print("Success.")

def process_folder(folder_path: str, vector_store) -> list[str]:
    """Recursively ingest every supported file in a folder."""
    processed = []
    for root, _, files in os.walk(folder_path):
        for f in files:
            ext = Path(f).suffix.lower()
            if ext in STRUCTURED_EXT or ext in FLAT_EXT:
                full_path = os.path.join(root, f)
                process_file(full_path, vector_store)
                processed.append(f)
    return processed

def main():
    if not os.path.exists(VAULT_DIR):
        os.makedirs(VAULT_DIR)
        print(f"Created '{VAULT_DIR}' directory. Please drop your files there and run again.")
        return

    try:
        from database import get_vector_store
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
