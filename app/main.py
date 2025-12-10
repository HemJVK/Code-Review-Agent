from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.api import router
from app.workflows import code_review  # Import to ensure nodes are registered
from app.state_store import GRAPHS
from app.workflows.graph_config import create_code_review_graph

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Load the default Code Review graph
    graph = create_code_review_graph()
    # Use a fixed ID for the default graph so it's easy to call
    graph_id = "default-code-review"
    GRAPHS[graph_id] = graph
    # Log that the graph is loaded (using print for stdout logging in simple app is acceptable, but let's be clean)
    # print(f"Loaded default graph: {graph_id}")
    yield
    # Shutdown logic if needed

app = FastAPI(title="Mini Agent Workflow Engine", lifespan=lifespan)

app.include_router(router)

@app.get("/")
def health_check():
    return {"status": "ok", "message": "Engine is running. Go to /docs for API."}
