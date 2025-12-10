import pytest
from fastapi.testclient import TestClient
from app.main import app
import time

# Workaround for possible TestClient version issue
# If TestClient(app) fails, it might be an issue with how starlette wraps httpx
# However, usually TestClient(app) is correct.
# Let's try to just pass the app as a positional argument.
# If that failed before, maybe we need `with TestClient(app) as client:` context manager usage in tests.

def test_health_check():
    with TestClient(app) as client:
        response = client.get("/")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"

def test_code_review_workflow_e2e():
    """
    Tests the full Code Review workflow using the default graph.
    """
    # 1. Define initial state with some "bad" code to trigger the loop
    initial_code = """
def my_func():
    print("Hello")
    # TODO: Fix this
""" + ("# Padding to make it complex " * 10) # Ensure length > 100 for complexity

    initial_state = {
        "code": initial_code,
        "quality_score": 0
    }

    # 2. Start the run
    # We use the ID "default-code-review" which we set in main.py lifespan
    run_req = {
        "graph_id": "default-code-review",
        "initial_state": initial_state
    }

    with TestClient(app) as client:
        response = client.post("/graph/run", json=run_req)
        assert response.status_code == 200
        data = response.json()
        run_id = data["run_id"]
        assert run_id is not None
        assert data["status"] == "pending"

        # 3. Poll for completion
        # Max wait time 10 seconds (the runner has sleeps, so it might take a few seconds)
        max_retries = 20
        final_state_data = None

        for _ in range(max_retries):
            resp = client.get(f"/graph/state/{run_id}")
            assert resp.status_code == 200
            state_data = resp.json()

            if state_data["status"] in ["completed", "failed"]:
                final_state_data = state_data
                break

            time.sleep(0.5)

        assert final_state_data is not None, "Workflow timed out"
        # Debug print if failed
        if final_state_data["status"] != "completed":
            print(f"FAILED RUN LOGS: {final_state_data.get('logs', [])}")

        assert final_state_data["status"] == "completed"

        # 4. Verify logic outcomes
        final_state = final_state_data["state"]

        # Should have extracted functions
        assert "my_func" in final_state.get("functions_found", []) or \
            any("def my_func" in s for s in final_state.get("functions_found", []))

        # Should have detected issues
        assert final_state.get("issue_count", 0) > 0

        # Should have looped until score >= 80.
        # Starts at 0, increments by 20. Need 4 loops -> 80.
        assert final_state["quality_score"] >= 80

        # Should be finalized
        assert final_state.get("final_verdict") == "Approved"

        # Code should have grown due to "Refactored" comments appended
        assert len(final_state["code"]) > len(initial_code)
