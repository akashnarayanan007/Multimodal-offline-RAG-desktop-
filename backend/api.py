import os
import shutil
import json
import tempfile
import io
import requests as http_requests
from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional

# Import our existing logic
import database
import config
from ingest import process_file, process_folder
import pyttsx3
from query import PROMPT_TEMPLATE
from langchain_ollama import OllamaLLM
from langchain_core.prompts import PromptTemplate


def resolve_ollama_model() -> str:
    """
    Dynamically detect which Ollama model to use.
    1. If config.OLLAMA_LLM_MODEL is installed or running, use it.
    2. Check api/ps for a model currently loaded in memory.
    3. Check api/tags for any model installed on disk.
    4. Fall back to the config default.
    """
    base_url = config.OLLAMA_BASE_URL.rstrip("/")
    
    # First, check if the config model is installed. If so, prioritize it!
    try:
        resp = http_requests.get(f"{base_url}/api/tags", timeout=3)
        if resp.status_code == 200:
            data = resp.json()
            installed_models = [m.get("name") for m in data.get("models", [])]
            if config.OLLAMA_LLM_MODEL in installed_models:
                print(f"[Model Resolver] Prioritizing configured model: {config.OLLAMA_LLM_MODEL}")
                return config.OLLAMA_LLM_MODEL
            # also check if the model with :latest matches
            if f"{config.OLLAMA_LLM_MODEL}:latest" in installed_models:
                print(f"[Model Resolver] Prioritizing configured model: {config.OLLAMA_LLM_MODEL}:latest")
                return f"{config.OLLAMA_LLM_MODEL}:latest"
    except Exception as e:
        print(f"[Model Resolver] config check failed: {e}")
        
    # Primary: check for a model currently running in memory
    try:
        resp = http_requests.get(f"{base_url}/api/ps", timeout=3)
        if resp.status_code == 200:
            data = resp.json()
            models = [m for m in data.get("models", []) if "embed" not in m.get("name", "").lower()]
            if models and models[0].get("name"):
                model_name = models[0]["name"]
                print(f"[Model Resolver] Found running model: {model_name}")
                return model_name
    except Exception as e:
        print(f"[Model Resolver] api/ps check failed: {e}")
    
    # Secondary: check for any model installed on disk
    try:
        resp = http_requests.get(f"{base_url}/api/tags", timeout=3)
        if resp.status_code == 200:
            data = resp.json()
            models = [m for m in data.get("models", []) if "embed" not in m.get("name", "").lower()]
            if models and models[0].get("name"):
                model_name = models[0]["name"]
                print(f"[Model Resolver] Found installed model: {model_name}")
                return model_name
    except Exception as e:
        print(f"[Model Resolver] api/tags check failed: {e}")
    
    # Fallback
    print(f"[Model Resolver] Using fallback model: {config.OLLAMA_LLM_MODEL}")
    return config.OLLAMA_LLM_MODEL

app = FastAPI()

# Enable CORS for the local React app
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

VAULT_PATH = os.environ.get("VAULT_PATH", "./ingest_vault")
if not os.path.exists(VAULT_PATH):
    os.makedirs(VAULT_PATH, exist_ok=True)

class QueryRequest(BaseModel):
    question: str
    chat_id: Optional[str] = None

@app.get("/health")
def health_check():
    try:
        # Actually verify Ollama is responding via HTTP
        response = http_requests.get("http://127.0.0.1:11434/api/version", timeout=2)
        if response.status_code == 200:
            return {"status": "ok", "ollama": True}
    except http_requests.exceptions.RequestException:
        pass
        
    return {
        "status": "error",
        "ollama": False,
        "message": "Ollama engine is not responding on 127.0.0.1:11434."
    }

@app.post("/ingest")
async def ingest_file(file: UploadFile = File(...), chat_id: Optional[str] = Form(None)):
    try:
        file_path = os.path.join(VAULT_PATH, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        collection_name = chat_id if chat_id else "multimodal_docs"
        vector_store = database.get_vector_store(collection_name=collection_name)
        process_file(file_path, vector_store)
        return {"status": "success", "filename": file.filename}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/ingest_folder")
async def ingest_folder(folder_path: str = Form(...), chat_id: Optional[str] = Form(None)):
    try:
        collection_name = chat_id if chat_id else "multimodal_docs"
        vector_store = database.get_vector_store(collection_name=collection_name)
        processed = process_folder(folder_path, vector_store)
        return {"status": "success", "files_ingested": processed, "count": len(processed)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/tts")
async def text_to_speech(request: QueryRequest):
    """Offline TTS — returns a WAV file."""
    try:
        import re
        # Remove markdown characters like asterisks, hashes, backticks that can confuse TTS
        clean_text = re.sub(r'[*#_~`]+', '', request.question)
        
        engine = pyttsx3.init()
        tmp_dir = tempfile.mkdtemp()
        buf_path = os.path.join(tmp_dir, "tts_output.wav")
        engine.save_to_file(clean_text, buf_path)
        engine.runAndWait()
        with open(buf_path, "rb") as f:
            audio_bytes = f.read()
        os.remove(buf_path)
        os.rmdir(tmp_dir)
        return StreamingResponse(io.BytesIO(audio_bytes), media_type="audio/wav")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/query")
async def query(request: QueryRequest):
    def generate():
        try:
            collection_name = request.chat_id if request.chat_id else "multimodal_docs"
            try:
                vector_store = database.get_vector_store(collection_name=collection_name)
            except Exception as e:
                yield f"Sorry, I encountered an error connecting to the local database: {str(e)}"
                return
            
            dynamic_model_name = resolve_ollama_model()
            print(f"[Query] Using model: {dynamic_model_name} for chat_id: {collection_name}")
            
            # Optimize Ollama LLM parameters
            llm = OllamaLLM(
                model=dynamic_model_name,
                base_url=config.OLLAMA_BASE_URL,
                num_ctx=4096, # Increase context window
                keep_alive=-1, # Keep model in memory for performance
                temperature=0.7
            )
            
            prompt = PromptTemplate(
                template=PROMPT_TEMPLATE,
                input_variables=["context", "question"]
            )
            
            # Retrieve context
            try:
                docs = vector_store.similarity_search(request.question, k=5)
                context_text = "\n\n".join([doc.page_content for doc in docs])
            except Exception as e:
                yield f"Sorry, I encountered an error searching the local documents: {str(e)}"
                return
            
            formatted_prompt = prompt.format(context=context_text, question=request.question)
            
            # Stream response
            try:
                for chunk in llm.stream(formatted_prompt):
                    yield chunk
            except Exception as e:
                yield f"\n[Model Error]: {str(e)}"

            # Emit evidence sources after the answer, on a marked final line
            sources = [{
                "source_file": d.metadata.get("source_file"),
                "file_type": d.metadata.get("file_type"),
                "page": d.metadata.get("page"),
                "slide_number": d.metadata.get("slide_number"),
                "sheet_name": d.metadata.get("sheet_name"),
                "start_time": d.metadata.get("start_time"),
                "end_time": d.metadata.get("end_time"),
            } for d in docs]
            yield f"\n__SOURCES__{json.dumps(sources)}"
                
        except Exception as e:
            yield f"Sorry, an unexpected error occurred answering your question: {str(e)}"

    return StreamingResponse(generate(), media_type="text/plain")

