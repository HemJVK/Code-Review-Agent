from fastapi import FastAPI
from app.api import router
from app.workflows import code_review # Import to ensure nodes are registered

app = FastAPI(title="Mini Agent Workflow Engine")

app.include_router(router)

@app.get("/")
def health_check():
    return {"status": "ok", "message": "Engine is running. Go to /docs for API."}