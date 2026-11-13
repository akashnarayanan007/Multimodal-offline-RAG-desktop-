from langchain_community.document_loaders import PyPDFLoader
import docx

def parse_pdf(file_path: str):
    """Returns list of (text, metadata) per page for evidence replay."""
    try:
        loader = PyPDFLoader(file_path)
        pages = loader.load()
        results = []
        for page in pages:
            if page.page_content.strip():
                page_num = page.metadata.get("page", 0) + 1  # 1-indexed for display
                results.append((page.page_content, {"page": page_num}))
        return results
    except Exception as e:
        print(f"Error parsing PDF {file_path}: {e}")
        return []

def parse_docx(file_path: str) -> str:
    """Extracts text from a .docx file using python-docx. Flat — no reliable page metadata."""
    try:
        doc = docx.Document(file_path)
        text = "\n".join(paragraph.text for paragraph in doc.paragraphs)
        return text
    except Exception as e:
        print(f"Error parsing DOCX {file_path}: {e}")
        return ""
