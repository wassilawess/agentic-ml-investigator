from fastapi import FastAPI
from app.api.routes import router

app = FastAPI(title="Agentic ML Investigator", version="1.0.0")
app.include_router(router)

@app.get("/health")
def health():
    return {"status": "ok", "service": "agentic-ml-investigator"}
