import uuid
from typing import Dict, Any

# In-memory storage for graphs and run states.
# Structure: { graph_id: GraphDefinition }
GRAPHS = {}

# Structure: { run_id: { "status": "running/completed", "state": {...}, "logs": [] } }
RUNS = {}

def create_run_entry(initial_state: Dict[str, Any]) -> str:
    run_id = str(uuid.uuid4())
    RUNS[run_id] = {
        "status": "pending",
        "state": initial_state,
        "logs": []
    }
    return run_id

def get_run_data(run_id: str):
    return RUNS.get(run_id)

def update_run_state(run_id: str, new_state: Dict[str, Any], status: str = None):
    if run_id in RUNS:
        RUNS[run_id]["state"] = new_state
        if status:
            RUNS[run_id]["status"] = status

def append_run_log(run_id: str, message: str):
    if run_id in RUNS:
        RUNS[run_id]["logs"].append(message)