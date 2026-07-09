from langchain_community.document_loaders import PyPDFLoader
import docx

def parse_pdf(file_path: str) -> str:
    """Extracts text from a PDF file using LangChain's PyPDFLoader."""
    try:
        loader = PyPDFLoader(file_path)
        pages = loader.load()
        text = "\n".join(page.page_content for page in pages)
        return text
    except Exception as e:
        print(f"Error parsing PDF {file_path}: {e}")
        return ""

def parse_docx(file_path: str) -> str:
    """Extracts text from a .docx file using python-docx."""
    try:
        doc = docx.Document(file_path)
        text = "\n".join(paragraph.text for paragraph in doc.paragraphs)
        return text
    except Exception as e:
        print(f"Error parsing DOCX {file_path}: {e}")
        return ""
