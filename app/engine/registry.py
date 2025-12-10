from typing import Callable, Dict

# Registry to hold available functions (Tools/Nodes)
NODE_REGISTRY: Dict[str, Callable] = {}

def register_node(name: str):
    """
    Decorator to register a function as a workflow node.
    The function must accept `state` (dict) and return a modified `state` (dict).
    """
    def decorator(func):
        NODE_REGISTRY[name] = func
        return func
    return decorator

def get_node_function(name: str):
    return NODE_REGISTRY.get(name)