import random
from app.engine.registry import register_node

# --- OPTION A: Code Review Mini-Agent ---

@register_node("extract_functions")
def extract_functions(state: dict) -> dict:
    code = state.get("code", "")
    # Simple mock: treat lines starting with 'def ' as functions
    functions = [line.strip() for line in code.split('\n') if line.strip().startswith("def ")]
    state["functions_found"] = functions
    state["logs"] = state.get("logs", []) + [f"Found {len(functions)} functions."]
    return state

@register_node("check_complexity")
def check_complexity(state: dict) -> dict:
    # Mock logic: complexity is proportional to length of code
    code_len = len(state.get("code", ""))
    complexity = "High" if code_len > 100 else "Low"
    state["complexity"] = complexity
    return state

@register_node("detect_issues")
def detect_issues(state: dict) -> dict:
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
    return state

@register_node("suggest_improvements")
def suggest_improvements(state: dict) -> dict:
    current_score = state.get("quality_score", 0)
    
    # Simulate an AI fixing the code iteratively
    state["code"] = state["code"] + "\n# Refactored for performance"
    
    # Increment score to eventually break the loop
    # In a real agent, this would depend on the actual fix quality
    new_score = current_score + 20 
    
    state["quality_score"] = new_score
    state["logs"].append(f"Applied fixes. New Quality Score: {new_score}")
    
    return state

@register_node("finalize_review")
def finalize_review(state: dict) -> dict:
    state["final_verdict"] = "Approved"
    state["logs"].append("Code review passed.")
    return state