"""
This module defines the REST API endpoints for the Agent Workflow Engine.
It handles graph creation, workflow execution, and state polling.
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks, WebSocket, WebSocketDisconnect
from app.models import GraphDefinition, RunRequest, RunResponse
from app.state_store import GRAPHS, RUNS, create_run_entry, get_run_data
from app.engine.runner import WorkflowRunner
from app.log_manager import manager
import uuid

router = APIRouter()

@router.post("/graph/create")
async def create_graph(graph: GraphDefinition):
    """
    Register a new graph structure.

    Args:
        graph: The definition of nodes and edges.

    Returns:
        JSON with the assigned graph_id.
    """
    graph_id = str(uuid.uuid4())
    GRAPHS[graph_id] = graph
    return {"graph_id": graph_id, "message": "Graph created successfully"}

async def _run_workflow_task(graph: GraphDefinition, run_id: str, initial_state: dict):
    """
    Background task wrapper for the workflow runner.

    Args:
        graph: The graph definition to execute.
        run_id: The unique ID for this execution run.
        initial_state: The initial state dictionary.
    """
    runner = WorkflowRunner(graph, run_id)
    await runner.run(initial_state)

@router.post("/graph/run")
async def run_graph(req: RunRequest, background_tasks: BackgroundTasks):
    """
    Start a workflow. 
    This returns immediately with a run_id. Execution happens in background.

    Args:
        req: RunRequest containing graph_id and initial_state.
        background_tasks: FastAPI background task handler.

    Returns:
        RunResponse with run_id and status.
    """
    if req.graph_id not in GRAPHS:
        raise HTTPException(status_code=404, detail="Graph not found")
    
    graph_def = GRAPHS[req.graph_id]
    
    # Initialize run state
    run_id = create_run_entry(req.initial_state)
    
    # Dispatch to background task (Async execution requirement)
    background_tasks.add_task(_run_workflow_task, graph_def, run_id, req.initial_state)
    
    return RunResponse(run_id=run_id, status="pending", message="Workflow started in background")

@router.get("/graph/state/{run_id}")
async def get_state(run_id: str):
    """
    Poll for the current state of a workflow.

    Args:
        run_id: The ID of the run to query.

    Returns:
        JSON containing the current state, status, and logs.
    """
    data = get_run_data(run_id)
    if not data:
        raise HTTPException(status_code=404, detail="Run ID not found")
    return data

@router.websocket("/ws/logs/{run_id}")
async def websocket_endpoint(websocket: WebSocket, run_id: str):
    """
    Stream logs for a specific workflow run via WebSocket.

    Args:
        websocket: The WebSocket connection.
        run_id: The ID of the run to subscribe to.
    """
    await manager.connect(websocket, run_id)
    try:
        while True:
            # Keep connection open. The runner will push messages via manager.
            # We listen for messages (e.g., ping) but mostly just keep the pipe open.
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket, run_id)
