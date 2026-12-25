import json
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles


BASE_DIR = Path(__file__).resolve().parent
STATUS_PATH = BASE_DIR / "parking_status.json"
FRONTEND_PATH = BASE_DIR / "frontend" / "index.html"

app = FastAPI(title="Parking Vision API")
app.mount("/frontend", StaticFiles(directory=BASE_DIR / "frontend"), name="frontend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return FileResponse(FRONTEND_PATH)


@app.get("/api")
def api_info():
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
