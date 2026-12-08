# Reaper on the Run

This repository contains two tools:

- **Reaper on the Run (RotR)** — An LLM-powered health education game where players learn about non-communicable diseases (NCDs) through dialogue with AI-driven NPCs. A RAG (Retrieval-Augmented Generation) system is integrated to ensure the accuracy of health knowledge delivered during gameplay.
- **NCD GUIDE** — A standalone interactive learning tool that serves as a control condition alongside RotR.

## Project Structure

```
1_Development/
├── start.py                     # Launcher script (select Chinese/English)
├── .gitignore
│
├── Server/1_Server/             # Backend (FastAPI + uvicorn, port 8000)
│   ├── main.py                  # Entry point, registers all routers
│   ├── chat.py                  # Game NPC dialogue (LangGraph + LLM)
│   ├── mentor.py                # Mentor RAG dialogue (Chroma + LangGraph)
│   ├── evaluator.py             # Dialogue evaluation
│   ├── eval_retriever.py        # RAG retrieval for evaluation
│   ├── STT.py                   # Speech-to-text
│   ├── log.py                   # Logging
│   ├── ncd_guide.py             # NCD GUIDE data API
│   ├── requirements.txt         # Python dependencies
│   ├── contents/                # Game config
│   │   ├── agents_config_en.json    # NPC config (English)
│   │   ├── agents_config_zh.json    # NPC config (Chinese)
│   │   ├── knowledge_points.json
│   │   ├── level_info.json
│   │   └── level_info_forMentor.json
│   └── ncd_guide_data/          # NCD GUIDE learning materials
│       ├── materials/           # Markdown articles
│       └── exercises/           # JSON exercises
│
├── Web_Vue/reaper_01/           # Frontend 1: Reaper on the Run (Vue 3 + Vite, port 3000)
│   ├── src/
│   │   ├── App_en.vue           # English UI
│   │   ├── App_zh.vue           # Chinese UI
│   │   └── main.js              # Selects version based on VITE_LANG env var
│   ├── server.js                # Production server (express, port 3000)
│   └── vite.config.js
│
├── NCD_GUIDE/ncd_guide_01/      # Frontend 2: NCD GUIDE (Vue 3 + Vite, port 3001)
│   ├── src/App.vue
│   ├── server.js                # Production server (express, port 3001)
│   └── vite.config.js
│
└── Server/chroma_langchain_db/  # Chroma vector database (required for RAG)
```

## Quick Start

This section walks through everything step by step. You don't need to be a programmer — just follow along in order. All commands below are meant to be run in a terminal (on Windows, that's **Command Prompt** or **PowerShell**).

### Step 1: Install the required software

Before running the project, you need two programs installed on your computer:

- **Python 3.12 or newer** — download from [python.org](https://www.python.org/downloads/). During installation, make sure to check the box that says "Add Python to PATH".
- **Node.js 20 or newer** — download from [nodejs.org](https://nodejs.org/) (choose the LTS version).

After installing both, you can verify they worked by opening a terminal and typing:

```bash
python --version
node --version
```

If each command prints a version number (e.g. `Python 3.12.4`, `v20.11.0`), you're good to go.

### Step 2: Open a terminal in the project folder

Open the folder where you downloaded/unzipped this project, then open a terminal *inside that folder*. On Windows, the easiest way is: open the folder in File Explorer, click on the address bar, type `cmd`, and press Enter — this opens a terminal already pointed at the right location.

All commands in the next steps assume you're standing in this project's root folder (the one containing `start.py`).

### Step 3: Install dependencies

This project has two parts — a Python "backend" (the server that talks to the AI) and two web-based "frontends" (what you see in the browser). Each needs its own dependencies installed, one time only.

**Backend (Python):**

```bash
python -m venv venv
venv\Scripts\activate
pip install -r Server\1_Server\requirements.txt
```

What this does: creates an isolated Python environment (`venv`) just for this project, switches into it, then downloads all the Python packages the backend needs. This may take a minute or two.

**Frontends (Node.js):**

```bash
cd Web_Vue/reaper_01
npm install

cd ../../NCD_GUIDE/ncd_guide_01
npm install
```

What this does: downloads all the packages each frontend needs to run. This is normal for web projects and may also take a minute or two per folder.

You only need to repeat Step 3 again if you re-download the project or the dependencies change — not every time you play.

### Step 4: Launch everything

Go back to the project's root folder (the one with `start.py`) and run:

```bash
python start.py
```

A small launcher window will guide you through the rest:

1. It will ask you to paste in your **DashScope API key**. This is a key that lets the game talk to the AI model. If you don't have one yet, get it for free at [bailian.console.aliyun.com](https://bailian.console.aliyun.com/) (Alibaba Cloud's AI platform — sign-up is required, but the key itself is what you paste here).
2. It will ask you to choose a language for "Reaper on the Run": type `1` for English or `2` for Chinese, then press Enter.
3. It will then automatically start all 3 services needed to run the game. Once you see "All services running!", everything is ready.

At that point, open your web browser and go to:
- http://localhost:3000/ to play **Reaper on the Run**
- http://localhost:3001/ to use **NCD GUIDE**

When you're done playing, go back to the launcher window and press Enter — this shuts everything down cleanly.

### Step 5 (optional): Starting things manually

The steps below are only needed if you want to start each part by hand instead of using `start.py` — for example, if you're developing/modifying the code. Regular users can skip this section.

```bash
# Backend (activate venv first)
cd Server/1_Server
set DASHSCOPE_API_KEY=your_key
set GAME_LANG=en
python -m uvicorn main:app --host 127.0.0.1 --port 8000

# Frontend 1 (build first)
cd Web_Vue/reaper_01
set VITE_LANG=en
npx vite build
node server.js

# Frontend 2
cd NCD_GUIDE/ncd_guide_01
node server.js
```

## Tech Stack

- **Backend**: FastAPI, LangGraph, LangChain, ChromaDB, DashScope (Alibaba Cloud)
- **Frontend**: Vue 3, Vite, Express
- **LLM**: Moonshot-Kimi-K2 (NPC chat), Qwen3-Max (mentor), Qwen-Plus (evaluator)
- **Embedding**: text-embedding-v4 (DashScope)
- **Speech Recognition**: Qwen3-ASR-Flash (DashScope)

## Notes

- The launcher auto-detects `./venv/` for Python. If not found, it uses system Python.
- Chroma vector database (`Server/chroma_langchain_db/`) is included in the repo — it is required for the RAG system to work.
- Frontend must be built (`npx vite build`) before accessing via the production server.

## Language Note

This game was originally developed in Chinese. The Chinese version is the primary and fully supported version. The English translation is incomplete — some UI elements, NPC dialogues, and in-game content may still appear in Chinese, and NPCs may occasionally switch to Chinese mid-conversation. We appreciate your understanding.
