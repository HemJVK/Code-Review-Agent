"""
This module provides the node registry decorator and lookup mechanism.
It allows functions to be registered as workflow nodes.
"""

from typing import Callable, Dict

# Registry to hold available functions (Tools/Nodes)
NODE_REGISTRY: Dict[str, Callable] = {}

def register_node(name: str):
    """
    Decorator to register a function as a workflow node.
    The function must accept `state` (dict) and return a modified `state` (dict).

    Args:
        name: The unique name to identify this node function.
    """
    def decorator(func):
        NODE_REGISTRY[name] = func
        return func
    return decorator

def get_node_function(name: str):
    """
    Retrieves a registered node function by name.

    Args:
        name: The name of the node function.

    Returns:
        The callable function or None if not found.
    """
    return NODE_REGISTRY.get(name)
