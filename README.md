# 🌐 Multimodal Offline RAG Desktop

<div align="center">

![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux-0078D6?style=for-the-badge&logo=windows&logoColor=white)
![Privacy](https://img.shields.io/badge/Privacy-100%25%20Air--Gapped%20Offline-22c55e?style=for-the-badge&logo=shield&logoColor=white)
![AI Runtime](https://img.shields.io/badge/AI%20Runtime-Ollama-black?style=for-the-badge&logo=ollama&logoColor=white)
![Vector DB](https://img.shields.io/badge/Vector%20DB-ChromaDB-blueviolet?style=for-the-badge)
![Python](https://img.shields.io/badge/Python%20Manager-Astral%20uv-DE5FE9?style=for-the-badge&logo=python&logoColor=white)
![Frontend](https://img.shields.io/badge/Desktop-Electron%20%2B%20React-61DAFB?style=for-the-badge&logo=react&logoColor=black)

<p align="center">
  <b>A privacy-first, enterprise-grade desktop application for offline Retrieval-Augmented Generation (RAG).</b><br>
  Query documents, spreadsheets, presentations, images, audio recordings, and videos locally with zero cloud telemetry.
</p>

</div>

---

## 📸 Application Showcase

### 1. Interactive Multimodal Chat & Source Attribution
> *Query complex documents and data. Responses feature exact source citations (PDF pages, spreadsheet sheets, image OCR) and one-click offline text-to-speech.*

<div align="center">
  <img src="docs/screenshots/chat-interface.png" alt="Multimodal RAG Desktop Chat Interface" width="920" style="border-radius: 8px; box-shadow: 0 10px 30px rgba(0,0,0,0.4);" />
</div>

<br>

### 2. Visual Reasoning & Audio Evidence
> *Extract insights from architectural blueprints, circuit schematics, and voice memos using local vision (Moondream) and speech (Faster-Whisper) models.*

<div align="center">
  <img src="docs/screenshots/multimodal-evidence.png" alt="Multimodal Vision and Audio Evidence" width="920" style="border-radius: 8px; box-shadow: 0 10px 30px rgba(0,0,0,0.4);" />
</div>

<br>

### 3. Automated Local Engine Diagnostics
> *Built-in health monitoring automatically checks local Ollama engine connectivity, model availability, and database readiness.*

<div align="center">
  <img src="docs/screenshots/system-health.png" alt="System Health Diagnostics" width="920" style="border-radius: 8px; box-shadow: 0 10px 30px rgba(0,0,0,0.4);" />
</div>

---

## ✨ Key Features

- **🔒 100% Offline & Air-Gapped Privacy**: Zero data ever leaves your computer. Telemetry is explicitly disabled across all vector store and model calls.
- **📄 Comprehensive Multimodal Ingestion**:
  - **Documents**: PDF (`pypdf`), Word (`python-docx`), Plain Text, Markdown.
  - **Spreadsheets**: Excel Workbooks (`.xlsx`), CSV (`openpyxl`, `pandas`) with sheet-level indexing.
  - **Presentations**: PowerPoint (`.pptx`) with per-slide grounding.
  - **Vision & Diagrams**: PNG, JPG, JPEG analyzed via **Moondream** vision model for detailed scene captions and OCR.
  - **Audio**: Speech transcription (`.mp3`, `.wav`, `.m4a`) powered by **Faster-Whisper** with exact timestamp segments.
  - **Video**: Keyframe visual analysis and embedded audio transcription (`.mp4`, `.mov`, `.avi`, `.mkv`).
- **🎯 Clickable Source Evidence & Grounding**: Every generated statement is backed by interactive citation chips (e.g., `📄 report.pdf p.4`, `📊 data.xlsx Q3_Summary`, `🎙️ site_audio.mp3 @142s`).
- **🔊 Built-in Offline Text-to-Speech (TTS)**: Listen to generated answers hands-free using local speech synthesis (`pyttsx3`).
- **🔄 Session-Isolated Knowledge Vault**: Each chat thread operates with its own isolated ChromaDB collection, allowing clean conversation switches and "New Chat" resets.
- **🧠 Dynamic Model Resolver**: Automatically discovers currently loaded Ollama models in memory or on disk; seamlessly switches between `llama3.2:3b`, `qwen2.5:7b`, `mistral`, or custom local LLMs.
- **⚡ Automated Zero-Config Python Runtime**: Powered by Astral `uv`, which silently provisions an isolated virtual environment and dependencies on first launch.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    subgraph UI ["🖥️ Desktop Layer (Electron + React 18)"]
        A[User Input / Document Upload] --> B[React 18 Frontend]
        B --> C[Electron Main Process & IPC]
    end

    subgraph Sidecar ["⚙️ Python Sidecar Management"]
        C -->|Portfinder & Child Process| D[FastAPI Backend Server]
    end

    subgraph Ingestion ["📥 Multimodal Ingestion Pipeline"]
        D -->|Documents / Text| P1[pypdf / python-docx / txt]
        D -->|Spreadsheets| P2[openpyxl / pandas]
        D -->|Presentations| P3[python-pptx]
        D -->|Images & Visuals| P4[Moondream Vision Model]
        D -->|Audio / Video| P5[Faster-Whisper Transcription]
    end

    subgraph Storage ["💾 Local Storage & Embeddings"]
        P1 & P2 & P3 & P4 & P5 --> CH[Recursive Text Splitter]
        CH --> EM[nomic-embed-text / sentence-transformers]
        EM --> VEC[(ChromaDB Vector Store<br/>Telemetry Disabled)]
    end

    subgraph QueryPipeline ["🔍 Retrieval & Generation"]
        D -->|Query Request| SIM[Similarity Search k=5]
        VEC --> SIM
        SIM --> CTX[Formatted Context + Citations]
        CTX --> LLM[Local Ollama LLM<br/>llama3.2:3b / qwen2.5]
        LLM -->|Token Streaming| B
        D -->|Offline Audio Synthesis| TTS[pyttsx3 Engine]
        TTS --> B
    end
```

---

## 📊 Supported File Formats & Extractors

| Category | File Extensions | Parser / Engine | Metadata Extracted |
| :--- | :--- | :--- | :--- |
| **Documents** | `.pdf` | `pypdf` | File name, page number, timestamp |
| **Documents** | `.docx`, `.txt`, `.md` | `python-docx`, native text parser | File name, chunk offsets |
| **Spreadsheets** | `.xlsx`, `.csv` | `openpyxl`, `pandas` | Sheet name, row context |
| **Presentations** | `.pptx` | `python-pptx` | Slide number, shape text |
| **Images** | `.png`, `.jpg`, `.jpeg` | `moondream` (Ollama Vision) | Visual summary, OCR tokens |
| **Audio** | `.mp3`, `.wav`, `.m4a` | `faster-whisper` | Transcribed text, start/end timestamps |
| **Video** | `.mp4`, `.mov`, `.avi`, `.mkv` | `ffmpeg-python`, `faster-whisper` | Scene frames, audio speech timestamps |

---

## 🚀 Quick Start Guide

### 1. Prerequisites

Before running the application, make sure you have:
1. **Astral `uv`** (Python environment manager):
   ```powershell
   # Windows (PowerShell)
   powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

   # Linux / macOS
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```
2. **Ollama** (Local AI Engine):
   - Download & install from [ollama.com](https://ollama.com).
3. **Download Required AI Models**:
   ```bash
   # Text embedding model (required for vector search)
   ollama pull nomic-embed-text

   # Vision model (required for image & visual processing)
   ollama pull moondream

   # Text generation model (default conversational LLM)
   ollama pull llama3.2:3b
   ```
   *(Note: You can also use `qwen2.5:7b`, `mistral`, or any text model of your choice; the app auto-detects installed models).*

---

### 2. Running the Pre-built Desktop Installer

#### Windows (`.exe` Installer)
1. Navigate to the `release/` directory.
2. Double-click `Multimodal RAG Desktop Setup 1.0.0.exe` and follow the installer.
3. Launch the app from the Start Menu or desktop shortcut.

#### Linux (`.rpm` Package)
```bash
sudo dnf install release/Multimodal-RAG-Desktop-1.0.0.x86_64.rpm
```

> [!IMPORTANT]
> **First Launch Initialization:**
> When opening the application for the first time, you may briefly see a **"Services Offline"** screen while `uv` initializes the local Python environment. Simply wait a moment and click **"Retry Connection"** once Ollama is detected.

---

## 💻 Developer Guide & Local Build

If you want to contribute, modify the code, or run from source:

### 1. Clone the Repository
```bash
git clone https://github.com/tharunmk/multimodal-rag-desktop.git
cd multimodal-rag-desktop
```

### 2. Install Node.js Dependencies
```bash
npm install
```

### 3. Run in Development Mode
This single command concurrently spins up the Vite dev server, starts Electron, and launches the FastAPI sidecar:
```bash
npm run dev
```

### 4. Running Components Individually (Debugging)

- **FastAPI Python Backend Only**:
  ```powershell
  cd backend
  uv run uvicorn api:app --reload --host 127.0.0.1 --port 8000
  ```

- **React Web UI Only** (accessible at `http://localhost:5173`):
  ```powershell
  npm run dev:react
  ```

### 5. Packaging Executables

- **Build for Windows (.exe)**:
  ```bash
  npm run package:win
  ```
- **Build for Linux (.rpm)**:
  ```bash
  npm run package:linux
  ```
Outputs are generated inside the `release/` folder.

---

## 📡 REST API Reference (FastAPI Backend)

The local Python sidecar exposes standard HTTP endpoints accessible on `127.0.0.1`:

| Method | Endpoint | Description | Payload / Parameters |
| :--- | :--- | :--- | :--- |
| `GET` | `/health` | Check Ollama and server health | None |
| `POST` | `/ingest` | Upload and parse a single multimodal file | `file` (multipart), `chat_id` (form) |
| `POST` | `/ingest_folder` | Ingest an entire local directory of files | `folder_path` (form), `chat_id` (form) |
| `POST` | `/query` | Stream RAG answer with grounding metadata | `{"question": "...", "chat_id": "..."}` |
| `POST` | `/tts` | Generate offline WAV speech audio | `{"question": "..."}` |

---

## ⚙️ Configuration & Customization

Key settings are configured in `backend/config.py` and can be overridden via `.env`:

```python
# Model Configurations
OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_LLM_MODEL = "llama3.2:3b"       # Swap with "qwen2.5:7b", "mistral", etc.
OLLAMA_VISION_MODEL = "moondream:latest"
OLLAMA_EMBEDDINGS_MODEL = "nomic-embed-text"

# Text Chunking Settings
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150
```

---

## ❓ Troubleshooting & FAQ

<details>
<summary><b>Q: The app shows "Services Offline: Ollama Engine is not responding".</b></summary>
<br>
Verify that Ollama is running on your machine by opening a terminal and checking:
```powershell
curl http://127.0.0.1:11434/api/version
```
If not running, launch it with:
```powershell
ollama serve
```
Then click <b>"Retry Connection"</b> in the app interface.
</details>

<details>
<summary><b>Q: How do I change the default text or vision model?</b></summary>
<br>
Simply pull your preferred model via Ollama:
```powershell
ollama pull mistral
# or
ollama pull qwen2.5:7b
```
The application dynamically detects active models running in memory or installed locally on disk.
</details>

<details>
<summary><b>Q: Where are my ingested documents and vector embeddings stored?</b></summary>
<br>
Files and ChromaDB vectors are stored inside the local operating system user data folder:
- **Windows**: `%APPDATA%\evaluathon\ingest_vault\`
- **Linux**: `~/.config/evaluathon/ingest_vault/`
No files or vector embeddings are ever uploaded to cloud servers.
</details>

---

## 📜 License

This project is licensed under the [MIT License](LICENSE).

<div align="center">
  <sub>Built for private, intelligent offline document intelligence.</sub>
</div>
