from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field

# Represents the generic state of our agent. 
# Using Any allows flexibility, but in a strict env, we might use a Union of Models.
WorkflowState = Dict[str, Any]

class NodeConfig(BaseModel):
    id: str
    function_name: str  # Must match a registered function
    
class EdgeConfig(BaseModel):
    source: str
    target: str
    condition: Optional[str] = None  # e.g., "state['quality_score'] < 80"

class GraphDefinition(BaseModel):
    nodes: List[NodeConfig]
    edges: List[EdgeConfig]
    start_node: str
    max_steps: int = Field(default=50, description="Safety limit to prevent infinite loops")

class RunRequest(BaseModel):
    graph_id: str
    initial_state: WorkflowState

class RunResponse(BaseModel):
    run_id: str
    status: str
    message: str
