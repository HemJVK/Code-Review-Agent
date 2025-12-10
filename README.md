# Mini Agent Workflow Engine

A simplified, lightweight backend engine for defining and executing agentic workflows using **Python** and **FastAPI**.

Designed as a "Mini LangGraph" alternative, this engine provides a robust foundation for building agentic applications. It supports node-based execution, shared state management, conditional branching, looping, and tool integration, all running asynchronously to ensure high performance and responsiveness.

## 🚀 Features

*   **Node-Edge Graph Architecture:** Define workflows via JSON configuration as nodes (functions) and edges (transitions).
*   **State Management:** A shared state dictionary flows between nodes, allowing complex data passing and persistence throughout the workflow.
*   **Conditional Branching:** Dynamically route execution based on state values (e.g., `if score < 80` then route to retry).
*   **Looping & Cyclic Graphs:** Native support for iterative improvement loops with automatic "max steps" protection to prevent infinite loops.
*   **Async & Non-blocking:** Powered by Python's `asyncio` and FastAPI's background tasks, allowing the API to handle multiple concurrent workflows without blocking.
*   **Observability:**
    *   **State Polling:** Check the status and current variable state of any run.
    *   **WebSocket Logging:** Real-time streaming of execution logs.
*   **Robustness:** Includes error handling for tool failures and thread-safe state updates.

## 📂 Project Structure

```text
agent_engine/
├── app/
│   ├── main.py                 # FastAPI entry point
│   ├── api.py                  # API Route handlers & WebSocket logic
│   ├── models.py               # Pydantic models (Graph, Node, Run definitions)
│   ├── state_store.py          # In-memory database (State & Logs)
│   ├── log_manager.py          # WebSocket log streaming logic
│   ├── engine/
│   │   ├── runner.py           # Core Async Engine logic (Graph Traversal)
│   │   └── registry.py         # Decorator/Registry for tools
│   └── workflows/
│       └── code_review.py      # Tool functions for "Code Review" example
├── test_suite.py               # Automated integration tests
├── pyproject.toml              # Project configuration & dependencies
├── uv.lock                     # Lockfile for reproducible builds
└── README.md                   # Documentation
```

## 🛠️ Setup and Installation

### Prerequisites
*   Python 3.9+
*   [uv](https://github.com/astral-sh/uv) (An extremely fast Python package installer and resolver)

### Installation
This project uses `uv` for dependency management.

1.  **Install uv** (if not already installed):
    ```bash
    curl -LsSf https://astral.sh/uv/install.sh | sh
    ```

2.  **Sync Dependencies**:
    This will create a virtual environment and install all required packages defined in `pyproject.toml`.
    ```bash
    uv sync
    ```

## 🏃‍♂️ Running the Engine

### Start the Server
Run the application using `uv run`. This ensures the command runs within the project's virtual environment.

```bash
uv run uvicorn app.main:app --reload
```

*   **Base URL:** `http://127.0.0.1:8000`
*   **Swagger UI (Docs):** `http://127.0.0.1:8000/docs`

## 📖 Usage Guide

Since the database is in-memory and starts empty, you must **Create** a graph structure before you can **Run** it. The following example demonstrates setting up a "Code Review" agent.

### 1. Define the Workflow (Create Graph)
Register the graph structure by sending a request to `/graph/create`. This defines the nodes and the logic connecting them.

**Endpoint:** `POST /graph/create`

```json
{
  "start_node": "extract",
  "nodes": [
    { "id": "extract", "function_name": "extract_functions" },
    { "id": "analyze", "function_name": "check_complexity" },
    { "id": "review", "function_name": "detect_issues" },
    { "id": "improve", "function_name": "suggest_improvements" }
  ],
  "edges": [
    { "source": "extract", "target": "analyze" },
    { "source": "analyze", "target": "review" },
    { "source": "review", "target": "improve" },
    { 
      "source": "improve", 
      "target": "extract", 
      "condition": "state.get('quality_score', 0) < 80" 
    }
  ]
}
```
> **Response:** Copy the `graph_id` returned (e.g., `550e84...`).

### 2. Run the Workflow
Execute the graph using the ID obtained above. This triggers a background task.

**Endpoint:** `POST /graph/run`

```json
{
  "graph_id": "<PASTE_GRAPH_ID_HERE>",
  "initial_state": {
    "code": "def hello():\n  print('world')\n  # TODO: refactor",
    "quality_score": 0
  }
}
```
> **Response:** Copy the `run_id` returned.

### 3. Monitor Progress
You can track the execution via standard HTTP polling or real-time WebSockets.

*   **Poll Status:** `GET /graph/state/{run_id}`
    *   Returns status (`queued`, `running`, `completed`, `failed`), the final state dictionary, and execution logs.
*   **Real-time Logs (WebSocket):** Connect via a WS client (like Postman or a custom frontend) to:
    *   `ws://127.0.0.1:8000/ws/logs/{run_id}`

## 🧩 Technical Details & Architecture

### Edge Configuration
Edges control the flow between nodes. They support conditional logic evaluated at runtime.
*   `source`: Current node ID.
*   `target`: Next node ID.
*   `condition`: A Python expression string (e.g., `state['score'] > 5`).
    *   **Security:** Conditions are evaluated in a sandboxed environment (using `ast.literal_eval` or restricted `eval`), allowing access only to the `state` dictionary and blocking imports or filesystem access.

### Safety Mechanisms
*   **Infinite Loop Protection:** The engine enforces a `max_steps` limit (default: 50) per run. If a workflow loops (e.g., quality score never reaches 80) beyond this limit, the engine halts execution to prevent resource exhaustion.
*   **Error Handling:** If a node function raises an exception, the workflow status updates to `failed` immediately, and the stack trace is logged to the run history.
*   **Concurrency:** State updates are handled per `run_id`, ensuring that multiple requests running simultaneously do not interfere with each other's data.

## 🧪 Testing

The project includes a robust automated test suite (`test_suite.py`) to verify system integrity.

**The test suite verifies:**
*   **Infinite Loop Protection:** Ensures the engine stops if conditions aren't met within the step limit.
*   **Error Handling:** Verifies graceful failure if a tool crashes or is missing.
*   **Conditional Branching:** Verifies logic properly skips or repeats nodes based on state values.
*   **Concurrency:** Runs multiple workflows simultaneously to ensure thread safety.

**To run the tests:**
Ensure the server is running in one terminal, then open a new terminal and run:
```bash
uv run python test_suite.py
```
