import asyncio
from typing import List, Optional
from app.models import GraphDefinition, EdgeConfig
from app.engine.registry import get_node_function
from app.state_store import update_run_state, append_run_log
from app.log_manager import manager

class WorkflowRunner:
    """
    Executes a graph definition against a generic state.
    Handles transitions, conditions, and async execution.
    """
    def __init__(self, graph_def: GraphDefinition, run_id: str):
        self.graph = graph_def
        self.run_id = run_id
        
        # Optimize edge lookups: Source Node -> List[EdgeConfig]
        self.adjacency_list = {}
        for edge in self.graph.edges:
            if edge.source not in self.adjacency_list:
                self.adjacency_list[edge.source] = []
            self.adjacency_list[edge.source].append(edge)

    async def log(self, message: str):
        """Helper to write to DB and WebSocket simultaneously."""
        formatted_msg = f"[Runner] {message}"
        append_run_log(self.run_id, formatted_msg)
        await manager.broadcast_log(self.run_id, formatted_msg)

    def _evaluate_condition(self, state: dict, condition: str) -> bool:
        """
        Safely evaluates a transition condition.
        In a real prod env, avoid `eval`. Use a rule engine or basic parsing.
        For this assignment, we trust the internal code logic.
        """
        try:
            # Allow the condition string to access 'state' variable
            # We use a limited global scope for slightly better safety, though eval is still risky
            return bool(eval(condition, {"__builtins__": None}, {"state": state}))
        except Exception as e:
            # We can't use async log here as this is a sync method,
            # so we'll just return False and let the runner handle "no next node" or fallback.
            # Ideally, we should log this failure.
            print(f"Condition evaluation failed: {e}")
            return False

    def _get_next_node(self, current_node_id: str, state: dict) -> Optional[str]:
        edges = self.adjacency_list.get(current_node_id, [])
        
        # Priority: Check conditional edges first
        for edge in edges:
            if edge.condition:
                if self._evaluate_condition(state, edge.condition):
                    return edge.target
        
        # Fallback: Check for unconditional edge
        for edge in edges:
            if not edge.condition:
                return edge.target
                
        return None # End of workflow

    async def run(self, initial_state: dict):
        current_node_id = self.graph.start_node
        state = initial_state
        
        await self.log(f"Workflow started. Initial Node: {current_node_id}")
        update_run_state(self.run_id, state, "running")

        # Safety mechanism: Prevent infinite loops
        steps = 0
        max_steps = self.graph.max_steps

        while current_node_id and steps < max_steps:
            steps += 1
            
            # 1. Find the configuration for the current node
            node_config = next((n for n in self.graph.nodes if n.id == current_node_id), None)
            if not node_config:
                await self.log(f"Error: Node config not found for {current_node_id}")
                break

            # 2. Get the actual Python function
            func = get_node_function(node_config.function_name)
            if not func:
                await self.log(f"Error: Function {node_config.function_name} not registered.")
                break

            # 3. Execute logic (Simulate async work if needed)
            await self.log(f"Executing Node: {current_node_id} ({node_config.function_name})")
            
            try:
                # Check if the function is async, await it if so; otherwise run synchronously
                if asyncio.iscoroutinefunction(func):
                    state = await func(state)
                else:
                    state = func(state)
            except Exception as e:
                await self.log(f"Exception in node {current_node_id}: {str(e)}")
                update_run_state(self.run_id, state, "failed")
                return

            update_run_state(self.run_id, state)

            # 4. Determine next step
            next_node = self._get_next_node(current_node_id, state)
            
            if next_node:
                await self.log(f"Transition: {current_node_id} -> {next_node}")
                current_node_id = next_node
                
                # Small sleep to make the WebSocket stream visible to human eyes
                await asyncio.sleep(0.5)
            else:
                await self.log(f"No outgoing edges for {current_node_id}. Workflow complete.")
                current_node_id = None

        if steps >= max_steps:
            await self.log(f"Terminated due to max step limit ({max_steps}).")
            update_run_state(self.run_id, state, "failed") # Or "terminated"
        else:
            update_run_state(self.run_id, state, "completed")
