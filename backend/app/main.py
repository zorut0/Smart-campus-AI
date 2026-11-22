from pathlib import Path
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List

from .schemas import (
    Module1Request,
    Module2Request,
    Module3Request,
    Module4Request,
    Module5Request,
)
from .storage import (
    storage,
    update_module1,
    update_module2,
    update_module3,
    update_module4,
    update_module5,
    get_dashboard,
)


BASE_DIR = Path(__file__).resolve().parents[1]
VIDEO_DIR = BASE_DIR / "data" / "videos"
VIDEO_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTS = {".mp4", ".avi", ".mov", ".mkv"}

app = FastAPI(title="Smart Campus API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok"}


def sync_videos() -> None:
    files = [
        path.name
        for path in VIDEO_DIR.iterdir()
        if path.is_file() and path.suffix.lower() in ALLOWED_EXTS
    ]
    storage.videos = sorted(set(files))


@app.post("/api/videos/upload")
async def upload_videos(files: List[UploadFile] = File(...)) -> dict:
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded")

    saved = []
    for upload in files:
        ext = Path(upload.filename).suffix.lower()
        if ext not in ALLOWED_EXTS:
            raise HTTPException(status_code=400, detail=f"Unsupported file: {upload.filename}")
        target = VIDEO_DIR / upload.filename
        content = await upload.read()
        target.write_bytes(content)
        saved.append(upload.filename)
        if upload.filename not in storage.videos:
            storage.videos.append(upload.filename)

    sync_videos()
    return {"saved": saved, "count": len(saved)}


@app.get("/api/videos")
def list_videos() -> dict:
    sync_videos()
    return {"videos": storage.videos}


@app.post("/api/module1/process")
def module1_process(payload: Module1Request) -> dict:
    sync_videos()
    video_id = payload.video_id
    if video_id is None:
        video_id = storage.videos[0] if storage.videos else None
    if not video_id:
        raise HTTPException(status_code=400, detail="No videos available")
    result = update_module1(
        video_id,
        payload.occupancy_capacity,
        payload.sample_interval_sec,
        payload.sample_count,
    )
    return {"module": "module1", **result}


@app.post("/api/module2/process")
def module2_process(payload: Module2Request) -> dict:
    result = update_module2()
    return {"module": "module2", **result}


@app.post("/api/module3/process")
def module3_process(payload: Module3Request) -> dict:
    density = payload.crowd_density
    if density is None:
        last_count = storage.module1["last_count"]
        density = min(1.0, last_count / 50.0)
    result = update_module3(density)
    return {"module": "module3", "crowd_density": density, **result}


@app.post("/api/module4/process")
def module4_process(payload: Module4Request) -> dict:
    current = payload.current_occupancy
    if current is None:
        current = storage.module1["last_count"]
    result = update_module4(current)
    return {"module": "module4", "current_occupancy": current, **result}


@app.post("/api/module5/assistant")
def module5_assistant(payload: Module5Request) -> dict:
    result = update_module5(payload.message)
    return {"module": "module5", **result}


@app.get("/api/dashboard")
def dashboard() -> dict:
    return get_dashboard()
