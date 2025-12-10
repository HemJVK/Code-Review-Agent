# Mini Agent Workflow Engine

A lightweight, asynchronous backend engine for defining and executing agentic workflows. Built with **Python** and **FastAPI**.

This engine allows you to define workflows as graphs (Nodes & Edges), featuring shared state management, conditional branching, and looping capabilities. It is designed to be a simplified version of frameworks like LangGraph.

## 🚀 Features

- **Graph-based Execution:** Define workflows using JSON configuration (Nodes, Edges, Conditions).
- **State Management:** A shared state dictionary flows between nodes, allowing complex data passing.
- **Control Flow:**
  - **Branching:** Conditional logic (e.g., `if score < 80 then retry`).
  - **Looping:** Cyclic graphs are supported with automatic "max steps" protection.
- **Async & Non-blocking:** Workflows run in background tasks, keeping the API responsive.
- **Concurrency:** Handles multiple simultaneous workflow runs without state collision.
- **Observability:**
  - Real-time status polling.
  - WebSocket endpoint for live log streaming (optional).

## 📂 Project Structure

```text
agent_engine/
├── app/
│   ├── main.py           # FastAPI Entry point
│   ├── api.py            # REST API Routes & WebSocket handlers
│   ├── models.py         # Pydantic Models for API & State
│   ├── state_store.py    # In-memory database (State & Logs)
│   ├── log_manager.py    # WebSocket Log Manager
│   ├── engine/
│   │   ├── runner.py     # Core Workflow Execution Engine
│   │   └── registry.py   # Tool/Node Function Registry
│   └── workflows/
│       └── code_review.py # Example: Code Review Agent Logic
├── test_suite.py         # Automated integration tests
├── requirements.txt      # Python dependencies
└── README.md             # Project documentation
```

## 🛠️ Installation & Run

### Install Dependencies

```bash
pip install fastapi uvicorn requests websockets
```

### Start the Server

```bash
uvicorn app.main:app --reload
```

The server will start at `http://127.0.0.1:8000`.

### Run the Test Suite
Open a separate terminal and run:

```bash
python test_suite.py
```

This will verify infinite loop protection, error handling, and concurrency.

## 📡 API Endpoints

### 1. Create a Graph

`POST /graph/create`
Defines the structure of nodes and edges.

**Body:**

```json
{
  "start_node": "extract",
  "nodes": [
    { "id": "extract", "function_name": "extract_functions" },
    { "id": "analyze", "function_name": "check_complexity" }
  ],
  "edges": [
    { "source": "extract", "target": "analyze" }
  ]
}
```

**Returns:** `{ "graph_id": "..." }`

### 2. Run a Workflow

`POST /graph/run`
Triggers the execution in the background.

**Body:**

```json
{
  "graph_id": "<YOUR_GRAPH_ID>",
  "initial_state": { "code": "def hello(): pass" }
}
```

**Returns:** `{ "run_id": "...", "status": "queued" }`

### 3. Get State / Poll Status

`GET /graph/state/{run_id}`
Returns the current status, state variables, and execution logs.

## 🧠 Sample Workflow: Code Review Agent

The project includes a built-in "Code Review" workflow (Option A from requirements).
It mocks a process that:

1. Extracts functions from code.
2. Checks complexity.
3. Detects issues.
4. Suggests improvements.
5. Loops until the quality score meets a threshold.

## 🛡️ Robustness

- **Infinite Loops:** The engine has a hard `max_steps` limit (default 50) to prevent workflows from hanging forever.
- **Error Handling:** If a tool fails or crashes, the workflow status is updated to failed immediately, preventing zombie processes.
- **Thread Safety:** State updates are handled per `run_id`, ensuring concurrent requests do not interfere with each other.
