from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.simulation import run_simulation

app= FastAPI(
    title="AGENTGIG API",
    description="Autonomous AI Agent Economy",
    version="0.1.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.get("/")
def home():
    return {
        "project": "AGENTGIG",
        "message": "The autonomous economy is online."
    }

@app.get("/health")
def health():

    return {"status": "healthy"}

@app.post("/simulation/run")
def start_simulation():

    return run_simulation()