import json
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware


BASE_DIR = Path(__file__).resolve().parent
STATUS_PATH = BASE_DIR / "parking_status.json"

app = FastAPI(title="Parking Vision API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {
        "name": "Parking Vision API",
        "status_endpoint": "/status",
        "health_endpoint": "/health",
    }


@app.get("/health")
def health():
    return {
        "ok": True,
        "status_file_exists": STATUS_PATH.exists(),
    }


@app.get("/status")
def status():
    if not STATUS_PATH.exists():
        raise HTTPException(
            status_code=404,
            detail="parking_status.json is not available. Run detect_spaces.py first.",
        )

    try:
        with STATUS_PATH.open("r") as file:
            return json.load(file)
    except json.JSONDecodeError as error:
        raise HTTPException(
            status_code=503,
            detail="Parking status is temporarily unavailable.",
        ) from error
