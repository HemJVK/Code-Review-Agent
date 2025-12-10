from app.models import GraphDefinition, NodeConfig, EdgeConfig

def create_code_review_graph() -> GraphDefinition:
    """
    Constructs the Code Review workflow graph programmatically.
    Structure:
      1. extract_functions -> check_complexity
      2. check_complexity -> detect_issues
      3. detect_issues -> suggest_improvements (if quality < 80)
      4. detect_issues -> finalize_review (if quality >= 80)
      5. suggest_improvements -> check_complexity (Loop)
    """
    return GraphDefinition(
        start_node="extract_functions",
        nodes=[
            NodeConfig(id="extract_functions", function_name="extract_functions"),
            NodeConfig(id="check_complexity", function_name="check_complexity"),
            NodeConfig(id="detect_issues", function_name="detect_issues"),
            NodeConfig(id="suggest_improvements", function_name="suggest_improvements"),
            NodeConfig(id="finalize_review", function_name="finalize_review"),
        ],
        edges=[
            EdgeConfig(source="extract_functions", target="check_complexity"),
            EdgeConfig(source="check_complexity", target="detect_issues"),
            # Conditional Branching
            EdgeConfig(
                source="detect_issues",
                target="suggest_improvements",
                condition="state.get('quality_score', 0) < 80"
            ),
            EdgeConfig(
                source="detect_issues",
                target="finalize_review",
                # Explicit condition or relying on order?
                # Runner checks conditional first.
                # Ideally, we should have a condition here too, or make the above condition exclusive.
                # If we don't put a condition, it acts as fallback.
                # However, detect_issues might have two conditional paths or one conditional + one fallback.
                # Let's use a condition for clarity.
                condition="state.get('quality_score', 0) >= 80"
            ),
            # Loop
            EdgeConfig(source="suggest_improvements", target="check_complexity"),
        ],
        max_steps=20  # Should settle within 20 steps
    )
