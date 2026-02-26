# The Local Sentinel 🛡️

A fully private, action-oriented research agent designed to run entirely locally on Apple Silicon (M-Series processors). The Local Sentinel fuses the advanced reasoning of **Llama 3.1 8B**, the contextual awareness of **GraphRAG (via LightRAG)**, and the autonomous execution capabilities of **SmolAgents & FastMCP**.

## Features

- 🔒 **100% Privacy Preserving**: Completely offline execution using `ollama`. No external API calls are made for the core LLM inference or embeddings.
- 🧠 **Agentic RAG**: Beyond semantic search, the agent explores local subgraph relations dynamically using explicit LightRAG tools to synthesize multi-hop complex answers.
- ⚡ **Action Layer (MCP)**: Utilizes the Model Context Protocol (`fastmcp`) to enable the agent to intelligently query the local file system and execute terminal commands securely.
- 🎨 **Multiple Interfaces**: Interact with the agent natively via the terminal, through an aesthetically pleasing dark-mode **Streamlit app**, or via an OpenAI-compatible endpoint connected to **Open WebUI**.

---

## 🏗️ Architecture Stack

*   **Brain / Orchestrator**: `smolagents` driving `llama3.1:8b`
*   **Knowledge Representation**: `lightrag-hku` (Hybrid vector DB + Graph ML) using `bge-m3` for dense knowledge retrival.
*   **Tooling Integration**: `fastmcp`
*   **User Interface**: `streamlit` & `docker` (Open WebUI)

## 🗂️ Project Structure

```text
RAG2.0/
├── src/                    # Core Python Application
│   ├── app.py              # Streamlit User Interface
│   ├── agent_orchestrator.py # SmolAgents CodeAgent setup 
│   ├── knowledge_layer.py  # LightRAG indexing/retrieval functions
│   └── action_layer.py     # FastMCP defined toolset
├── data/
│   ├── knowledge/          # Put your markdown/text files here for indexing
│   └── graph/              # Auto-generated Vector and Graph DBs
├── .venv/                  # Python Virtual Environment
├── docker-compose.yml      # Open WebUI configuration
├── requirements.txt        # PIP Dependencies
└── README.md               # You are here
```

---

## 🚀 Getting Started

### Prerequisites

1.  **Mac with Apple Silicon (M1/M2/M3/M4)** is heavily recommended for optimal execution.
2.  **Ollama** must be installed on your host machine.
    ```bash
    brew install ollama
    ollama run llama3.1:8b
    ```

### 1. Environment Setup

Create the local virtual environment and install all dependencies:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install streamlit
```

### 2. Injecting Knowledge (Indexing)

Before asking complex RAG queries, you need to embed data into the graph. Place your Markdown or text files in the `data/knowledge/` directory, then run the indexer:

```bash
cd src
source ../.venv/bin/activate

# Index specific documents
python knowledge_layer.py index ../data/knowledge/sample_doc_1_ai.md
```

### 3. Launching the Interfaces

You can interact with The Local Sentinel in three distinct ways depending on your needs.

#### Option A: Streamlit UI (Native, Recommended)
For a stunning, local chat interface with session history immediately tied into the Python orchestrator:
```bash
cd src
source ../.venv/bin/activate
streamlit run app.py
```
*Access it via your browser at `http://localhost:8501`*

#### Option B: Terminal Orchestrator
For fast script integrations or command-line testing:
```bash
cd src
source ../.venv/bin/activate
python agent_orchestrator.py "What is the Action Layer?"
```

#### Option C: Open WebUI (Docker)
For a persistent, ChatGPT clone style layout:
```bash
docker-compose up -d
```
*Access it via your browser at `http://localhost:3000`*

---

## 🛠️ Modifying the Agent

- **Adding New Commands**: To give the agent new capabilities, head to `src/action_layer.py` and register new Python functions with the `@mcp.tool()` decorator.
- **Tweaking Graph Extraction**: Modify `src/knowledge_layer.py` to change the chunk size, graph extraction models, or vector databases used by LightRAG.
- **Safety Overrides**: The terminal access tool (`execute_opencode_command`) in `action_layer.py` currently explicitly bars dangerous operations like `rm`, `sudo`, and networking calls. Review these fail-safes before production deployment.
