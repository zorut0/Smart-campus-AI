from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
import cv2
import asyncio
import os

from app.routes.people import router as people_router
from app.routes.emotion import router as emotion_router
from app.routes.entry_exit import router as entry_exit_router
from app.routes.crowd import router as crowd_router
from app.routes.rl import router as rl_router
from app.routes.rooms import router as rooms_router
from app.routes.websocket import router as websocket_router
from app.routes.anomaly import router as anomaly_router
from app.services.room_service import get_video_path

app = FastAPI()

# CORS (for frontend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register all routers
app.include_router(people_router)
app.include_router(emotion_router)
app.include_router(entry_exit_router)
app.include_router(crowd_router)
app.include_router(rl_router)
app.include_router(rooms_router)
app.include_router(websocket_router)
app.include_router(anomaly_router)

@app.get("/")
def root():
    return {"status": "Backend running"}

# Live streaming endpoint
@app.get("/video/{classroom_id}")
async def video_stream(classroom_id: str):
    """Stream classroom video with optimized encoding"""
    try:
        video_path = get_video_path(classroom_id)
    except ValueError:
        return {"error": "Classroom not found"}

    if not os.path.exists(video_path):
        return {"error": "Video file not found"}
    
    async def generate():
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            return
        
        # Get video FPS for smooth playback
        fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
        frame_delay = 1.0 / fps
        
        # Get video properties for resizing
        frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        # Resize to 640x480 for faster streaming
        target_width, target_height = 640, 480
        if frame_width > target_width or frame_height > target_height:
            scale = min(target_width / frame_width, target_height / frame_height)
            new_width = int(frame_width * scale)
            new_height = int(frame_height * scale)
        else:
            new_width, new_height = frame_width, frame_height
        
        frame_count = 0
        while True:
            ret, frame = cap.read()
            if not ret:
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)  # Restart video
                continue
            
            frame_count += 1
            # Skip every other frame for smoother streaming (15 FPS)
            if frame_count % 2 != 0:
                continue
            
            # Resize frame to reduce bandwidth
            if frame.shape[1] != new_width or frame.shape[0] != new_height:
                frame = cv2.resize(frame, (new_width, new_height), interpolation=cv2.INTER_LINEAR)
            
            # Encode frame to JPEG with higher quality for smooth playback
            ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 75])
            if not ret:
                continue
            
            frame_bytes = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n'
                   b'Content-Length: ' + str(len(frame_bytes)).encode() + b'\r\n\r\n'
                   + frame_bytes + b'\r\n')
            
            # Use actual video timing for smooth playback
            await asyncio.sleep(frame_delay * 2)  # *2 because we skip every other frame
    
    return StreamingResponse(generate(), media_type="multipart/x-mixed-replace; boundary=frame")
