import random
from app.engine.registry import register_node

# --- OPTION A: Code Review Mini-Agent ---

@register_node("extract_functions")
def extract_functions(state: dict) -> dict:
    """Extracts function definitions from the code."""
    code = state.get("code", "")
    # Simple mock: treat lines starting with 'def ' as functions
    functions = [line.strip() for line in code.split('\n') if line.strip().startswith("def ")]
    state["functions_found"] = functions

    # Initialize logs if not present
    if "logs" not in state:
        state["logs"] = []

    state["logs"].append(f"Found {len(functions)} functions.")
    return state

@register_node("check_complexity")
def check_complexity(state: dict) -> dict:
    """Checks the complexity of the code based on length."""
    code_len = len(state.get("code", ""))
    # Mock logic: complexity is proportional to length of code
    # We lower the threshold slightly to ensure 'High' complexity triggers in tests if needed
    complexity = "High" if code_len > 100 else "Low"
    state["complexity"] = complexity
    return state

@register_node("detect_issues")
def detect_issues(state: dict) -> dict:
    """Detects basic code issues like print usage or TODOs."""
    issues = []
    code = state.get("code", "")
    
    if "print(" in code:
        issues.append("Avoid using print() in production.")
    if "TODO" in code:
        issues.append("Unresolved TODO found.")
    
    # If the complexity was high from previous step
    if state.get("complexity") == "High":
        issues.append("Code is too complex, consider splitting.")

    state["issues"] = issues
    state["issue_count"] = len(issues)

    # Ensure quality_score is initialized
    if "quality_score" not in state:
        state["quality_score"] = 0

    # If no issues, we might want to bump quality score immediately,
    # but for this specific loop demo, we rely on suggest_improvements to bump it.

    return state

@register_node("suggest_improvements")
def suggest_improvements(state: dict) -> dict:
    """Mocks an AI improvement step by modifying code and increasing score."""
    current_score = state.get("quality_score", 0)
    
    # Simulate an AI fixing the code iteratively
    # We append a comment to mock "changes"
    state["code"] = state["code"] + "\n# Refactored for performance"
    
    # Increment score to eventually break the loop
    # In a real agent, this would depend on the actual fix quality
    new_score = current_score + 20 
    
    state["quality_score"] = new_score
    if "logs" not in state:
        state["logs"] = []
    state["logs"].append(f"Applied fixes. New Quality Score: {new_score}")
    
    return state

@register_node("finalize_review")
def finalize_review(state: dict) -> dict:
    """Finalizes the review process."""
    state["final_verdict"] = "Approved"
    if "logs" not in state:
        state["logs"] = []
    state["logs"].append("Code review passed.")
    return state
