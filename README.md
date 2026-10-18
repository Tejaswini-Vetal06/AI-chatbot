# ⚡ ChatGPT Clone - Local Offline AI Assistant

A full-featured, private, ChatGPT clone built with **Python**, **Streamlit**, and **Ollama**. Runs 100% locally and offline on your machine with zero data leaving your computer.

![Theme](https://img.shields.io/badge/UI-ChatGPT%20Dark%20Theme-10a37f?style=for-the-badge)
![Privacy](https://img.shields.io/badge/Privacy-100%25%20Local%20%26%20Offline-success?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge)

---

## ✨ Features

- **ChatGPT Look & Feel:**
  - Modern dark-mode aesthetics with authentic ChatGPT colors (`#212121`, `#171717`, `#10a37f` emerald green accents).
  - Empty-state hero greeting (*"What can I help with today?"*) and clickable starter prompt cards.
  - Speech bubbles for User and ChatGPT with custom avatars.
  - Code syntax highlighting with copy buttons, formatted tables, LaTeX math, and markdown.

- **Real-Time Token Streaming:**
  - Fast, responsive word-by-word streaming responses just like ChatGPT.

- **Sidebar Chat History & Session Management:**
  - **➕ New Chat:** Instantly start a new conversation.
  - **Recent Chats:** Persistent conversation history saved automatically to `data/conversations.json`.
  - **Rename & Delete:** Edit session titles or remove old conversations with 1 click.
  - **Export Chat:** Download conversations as formatted Markdown files.

- **System Personas & Custom Prompts:**
  - 🤖 **Helpful Assistant (Default ChatGPT)**
  - 💻 **Senior Software Engineer & Architect**
  - 🧠 **Science & Tech Explainer (ELI5)**
  - ✍️ **Creative Writer & Copywriter**
  - ⚡ **Concise & Direct**
  - 🛠️ **Custom System Prompt** (enter your own instructions!)

- **Local LLM Integration (Ollama):**
  - Connects to Ollama running locally at `http://localhost:11434`.
  - Dynamically detects and lists installed models (e.g. `llama3.2`, `mistral`, `deepseek-r1`, `phi3`).
  - Adjustable temperature and top-p generation parameters.

- **Built-in Demo Simulator Mode:**
  - Works **immediately out of the box** even before you install Ollama!
  - Provides realistic streaming AI responses to questions, code generation, and explanations.

---

## 🚀 Quick Start

### 1. Launch the Application

#### Option A: One-Click Launcher (Windows)
Double-click `run.bat` or execute in terminal:
```cmd
run.bat
```

#### Option B: PowerShell / Terminal
```powershell
python -m streamlit run app.py
```

The app will open automatically in your browser at `http://localhost:8510`.

---

## 🧠 Connecting Local Offline AI (Ollama)

To run real neural network models on your hardware:

### Step 1: Install Ollama
Download and run the installer from **[ollama.com](https://ollama.com)**, or install via Windows Package Manager:
```powershell
winget install Ollama.Ollama
```

### Step 2: Download a Model
Open PowerShell or Command Prompt and run any model of your choice:

```bash
# Recommended: Fast & capable model (3B parameters, ~2.0 GB)
ollama run llama3.2

# Or DeepSeek's popular reasoning model
ollama run deepseek-r1:1.5b

# Or Microsoft Phi-3 Mini (3.8B parameters)
ollama run phi3

# Or Mistral (7B parameters)
ollama run mistral
```

### Step 3: Refresh in App
1. Go to the sidebar under **Advanced Parameters**.
2. Click **🔄 Refresh / Test Ollama**.
3. Select your model from the **AI Model** dropdown and start chatting!

---

## 📂 Project Structure

```
AI-chatbot/
│
├── app.py                  # Main Streamlit application with chat interface
├── chat_manager.py         # Session persistence and conversation history
├── llm_client.py           # Ollama API streaming client & demo simulator
├── styles.py               # Custom ChatGPT dark-theme CSS injection
├── test_app.py             # Automated unit tests
│
├── .streamlit/
│   └── config.toml         # Streamlit theme & server configuration
│
├── data/
│   └── conversations.json  # Saved chat history (auto-generated)
│
├── requirements.txt        # Python dependencies
├── run.bat                 # Windows batch launcher
├── run.ps1                 # PowerShell launcher
└── README.md               # Documentation
```

---

## 🛠️ Testing
To run the automated test suite:
```bash
python test_app.py
```

