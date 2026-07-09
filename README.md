# Multimodal RAG Desktop App

Welcome to **Multimodal RAG Desktop**, a powerful, privacy-first, offline desktop application designed for Retrieval-Augmented Generation (RAG) analytics. It enables you to securely chat with your documents and multimodal data directly on your local machine, powered by local LLMs via Ollama. 

---

## 1. Project Overview

Multimodal RAG Desktop is a standalone application that leverages advanced AI models locally on your hardware. By processing your data completely offline, it guarantees strict privacy—no data is ever sent to the cloud. Whether you are analyzing text documents or processing visuals, the application seamlessly routes your queries to the appropriate local text, embedding, and vision models to generate accurate, context-aware responses.

---

## 2. Windows Setup Guide (.exe)

Follow these steps to set up the dependencies and install the application on your Windows machine.

### Step 1: Install `uv` (Python Package Manager)
The application relies on `uv` to manage its isolated Python environment. Open **PowerShell** and run the exact command below to install it globally:
```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### Step 2: Install Ollama
Ollama is required to run the local AI models. In the same PowerShell window, install Ollama by running:
```powershell
irm https://ollama.com/install.ps1 | iex
```

### Step 3: Download the Required AI Models
Once Ollama is installed, you need to pull the specific models used by the application. Run these commands in your PowerShell:

- **Embedding Model** (Required for document search):
  ```powershell
  ollama pull nomic-embed-text
  ```
- **Vision Model** (Required for processing images/visuals):
  ```powershell
  ollama pull moondream
  ```
- **Text Model** (Default for chatting and reasoning):
  ```powershell
  ollama pull llama3.2:3b
  ```
  *(Note: `llama3.2:3b` is the default text model configured out-of-the-box, but you can swap this for any other text model you prefer by simply pulling it via Ollama.)*

### Step 4: Run the Application
1. Download the compiled `.exe` installer.
2. Double-click the `.exe` file and follow the standard installation wizard.
3. Launch the application from your Start Menu.

---

## 3. Fedora Linux Setup Guide (.rpm)

Follow these steps to set up the dependencies and install the application on Fedora Linux.

### Step 1: Install `uv` (Python Package Manager)
Open your terminal and run the exact bash command below:
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### Step 2: Install Ollama
Next, install Ollama to run your local AI models:
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

### Step 3: Download the Required AI Models
After installing Ollama, pull the required models by running:

- **Embedding Model**:
  ```bash
  ollama pull nomic-embed-text
  ```
- **Vision Model**:
  ```bash
  ollama pull moondream
  ```
- **Text Model**:
  ```bash
  ollama pull llama3.2:3b
  ```
  *(Note: Feel free to swap `llama3.2:3b` for another preferred text model by pulling it via Ollama.)*

### Step 4: Install and Run the Application
1. Download the compiled `.rpm` file.
2. Install it using `dnf` by running:
   ```bash
   sudo dnf install <path_to_downloaded_file.rpm>
   ```
3. Once installed, launch the application from your application menu or terminal.

---

## 4. First Launch Expectations

> [!IMPORTANT]
> **On Your Very First Launch:**
> When you open the application for the first time, you might see a **"Services Offline"** screen for a few minutes. 
> 
> **This is completely normal!** In the background, `uv` is silently downloading an isolated Python environment and installing all the necessary packages for the AI backend to run. 
> 
> Simply wait a few moments and click the **"Retry Connection"** button in the UI. Once the background setup is complete, the application will connect successfully and you can begin using it.

---

## Developer Guide

If you are a developer looking to build or contribute to this project:

### Prerequisites
- Node.js (v18+)
- `uv` Python package manager
- Ollama (running locally)

### Installation & Development
1. Install JavaScript dependencies:
   ```bash
   npm install
   ```
2. Start the application in development mode (Python dependencies are automatically installed via `uv` when the app starts):
   ```bash
   npm run dev
   ```

### Building for Production
- **Windows**: `npm run package:win`
- **Linux**: `npm run package:linux`
