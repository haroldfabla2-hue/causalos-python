import socket
import logging
import uvicorn
from typing import Optional, List, Dict, Any
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from .. import CausalMemory
from ..models import ActionType, Severity, CausalRecord, DownstreamEffect

logger = logging.getLogger("causal-server")

app = FastAPI(title="CausalOS API", description="REST interface for CausalOS memory")
memory_instance: Optional[CausalMemory] = None

# Request Models
class RecordRequest(BaseModel):
    action_type: ActionType
    action_detail: str
    outcome: str
    intent: Optional[str] = None
    severity: Severity = Severity.NONE
    context: Optional[Dict[str, Any]] = None
    tags: Optional[List[str]] = None
    metadata: Optional[Dict[str, Any]] = None

class RecallRequest(BaseModel):
    action_detail: str
    top_k: int = 5
    threshold: float = 0.6

class AppendRequest(BaseModel):
    record_id: str
    description: str
    severity: Severity

def get_memory():
    if memory_instance is None:
        raise HTTPException(status_code=503, detail="CausalMemory service unavailable")
    return memory_instance

@app.get("/health")
def health():
    return {"status": "ok", "version": "0.1.1"}

@app.post("/record", response_model=Optional[CausalRecord])
def record(req: RecordRequest):
    mem = get_memory()
    try:
        res = mem.record(**req.model_dump())
        if res is None:
            raise HTTPException(status_code=503, detail="Database write failure")
        return res
    except Exception as e:
        if not mem.fail_safe:
            raise HTTPException(status_code=500, detail=str(e))
        raise HTTPException(status_code=503, detail=f"Database error: {e}")

@app.post("/recall", response_model=List[CausalRecord])
def recall(req: RecallRequest):
    mem = get_memory()
    try:
        return mem.recall(**req.model_dump())
    except Exception as e:
        if not mem.fail_safe:
            raise HTTPException(status_code=500, detail=str(e))
        raise HTTPException(status_code=503, detail=f"Database error: {e}")

@app.post("/append")
def append(req: AppendRequest):
    mem = get_memory()
    try:
        mem.append_downstream(req.record_id, req.description, req.severity)
        return {"status": "success"}
    except Exception as e:
        if not mem.fail_safe:
            raise HTTPException(status_code=500, detail=str(e))
        raise HTTPException(status_code=503, detail=f"Database error: {e}")

@app.get("/history", response_model=List[CausalRecord])
def history(session_id: Optional[str] = Query(None)):
    mem = get_memory()
    try:
        return mem.graph(session_id=session_id)
    except Exception as e:
        if not mem.fail_safe:
            raise HTTPException(status_code=500, detail=str(e))
        raise HTTPException(status_code=503, detail=f"Database error: {e}")

@app.get("/graph", response_model=List[CausalRecord])
def graph():
    mem = get_memory()
    try:
        return mem.graph()
    except Exception as e:
        if not mem.fail_safe:
            raise HTTPException(status_code=500, detail=str(e))
        raise HTTPException(status_code=503, detail=f"Database error: {e}")

def run_server(host: str, port: int, db: str):
    global memory_instance
    
    try:
        memory_instance = CausalMemory(db_path=db)
        # Verify DB health on startup
        memory_instance.store.search_records(limit=1)
    except Exception as e:
        logger.warning(f"⚠️ CausalOS server started with database issues: {e}")
        # Note: memory_instance might be partially initialized or failed.
    
    # Deployment Header
    print(f"\nCausalOS server running on http://{host}:{port}")
    print(f"Agent ID: {socket.gethostname()}")
    print(f"Database: {db}")
    print("Press Ctrl+C to stop.\n")
    
    uvicorn.run(app, host=host, port=port, log_level="warning")
