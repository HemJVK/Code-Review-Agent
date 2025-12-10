# Mini Agent Workflow Engine

A simplified backend engine for defining and executing agentic workflows using Python and FastAPI. This engine supports state management, conditional branching, looping, and tool integration (nodes).

## Features

- **Node-Edge Graph Architecture**: Define workflows as nodes (functions) and edges (transitions).
- **Conditional Branching**: dynamically route execution based on state values.
- **Looping**: Support for cyclic graphs (e.g., iterative improvement loops).
- **Async Execution**: Powered by Python's `asyncio` and FastAPI's background tasks.
- **WebSocket Logging**: Real-time streaming of execution logs.
- **State Persistence**: In-memory storage for workflow states and history.

## Project Structure

```
agent_engine/
├── app/
│   ├── main.py                 # FastAPI entry point
│   ├── api.py                  # API Route handlers
│   ├── models.py               # Pydantic models for API and State
│   ├── state_store.py          # In-memory storage
│   ├── log_manager.py          # WebSocket log streaming
│   ├── engine/
│   │   ├── graph.py            # Graph definition logic (unused placeholder)
│   │   ├── runner.py           # Async Engine to execute graph
│   │   └── registry.py         # Decorator/Registry for tools
│   └── workflows/
│       ├── code_review.py      # Implementation of "Option A: Code Review"
│       └── graph_config.py     # Graph structure definition for Code Review
└── tests/
    └── test_e2e.py             # End-to-end integration tests
```

## Setup and Installation

1.  **Prerequisites**: Python 3.9+
2.  **Install Dependencies**:
    ```bash
    pip install fastapi uvicorn httpx
    # For testing
    pip install pytest
    ```

## Running the Engine

1.  Start the server:
    ```bash
    uvicorn app.main:app --reload
    ```
2.  The API will be available at `http://127.0.0.1:8000`.
3.  Interactive API docs (Swagger UI) are at `http://127.0.0.1:8000/docs`.

## Usage Guide

### 1. Default "Code Review" Workflow

The system pre-loads a default "Code Review" workflow (Graph ID: `default-code-review`) on startup. This workflow mocks a process of:
1.  Extracting functions from code.
2.  Checking complexity.
3.  Detecting issues.
4.  Looping to "suggest improvements" until a quality score of 80 is reached.
5.  Finalizing the review.

**To run it:**

Send a POST request to `/graph/run`:
```json
POST /graph/run
{
  "graph_id": "default-code-review",
  "initial_state": {
    "code": "def hello():\n  print('world')\n  # TODO: refactor",
    "quality_score": 0
  }
}
```

### 2. Creating Custom Graphs

You can define your own graphs by POSTing to `/graph/create`.

**Nodes**: Must match functions registered with `@register_node` (see `app/workflows/code_review.py` for examples).

**Edges**:
- `source`: ID of the start node.
- `target`: ID of the destination node.
- `condition` (Optional): A Python expression string that evaluates to True/False. It can access the `state` variable. Example: `"state['score'] > 5"`.

**Example Payload**:
```json
{
  "start_node": "node_a",
  "nodes": [
    {"id": "node_a", "function_name": "my_function_a"},
    {"id": "node_b", "function_name": "my_function_b"}
  ],
  "edges": [
    {"source": "node_a", "target": "node_b", "condition": "state['value'] > 10"}
  ],
  "max_steps": 50
}
```

### 3. Monitoring

- **Poll Status**: GET `/graph/state/{run_id}` to see the current state and logs.
- **Real-time Logs**: Connect via WebSocket to `/ws/logs/{run_id}`.

## API Endpoints

- `POST /graph/create`: Create a new workflow definition.
- `POST /graph/run`: Start a workflow execution.
- `GET /graph/state/{run_id}`: Get the status and state of a run.
- `WS /ws/logs/{run_id}`: WebSocket for streaming logs.

## Testing

Run the end-to-end tests to verify the engine and the code review workflow:
```bash
PYTHONPATH=. pytest tests/test_e2e.py
```
