from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import asyncio
from app.services.people_service import run_people_detection
from app.services.emotion_service import get_emotion_summary
import traceback

router = APIRouter()

# People websocket with proper error handling
@router.websocket("/ws/people/{classroom_id}")
async def people_ws(websocket: WebSocket, classroom_id: str):
    await websocket.accept()
    
    try:
        stream = run_people_detection(classroom_id)
        
        # Skip initial frames (10 frames)
        for _ in range(10):
            try:
                next(stream)
            except StopIteration:
                break
        
        # Stream every 6th frame for better performance (5x faster than before)
        frame_counter = 0
        for count, _ in stream:
            frame_counter += 1
            if frame_counter % 6 == 0:  # Send every 6th frame
                try:
                    await websocket.send_json({
                        "classroom_id": classroom_id,
                        "people_count": count
                    })
                    await asyncio.sleep(0.2)  # Increased delay to reduce load
                except:
                    break
    except WebSocketDisconnect:
        print(f"WebSocket disconnected for people/{classroom_id}")
    except Exception as e:
        print(f"WebSocket error for people/{classroom_id}: {e}")
        traceback.print_exc()


# Emotion websocket with caching and error handling
@router.websocket("/ws/emotion/{classroom_id}")
async def emotion_ws(websocket: WebSocket, classroom_id: str):
    await websocket.accept()

    try:
        while True:
            try:
                data = get_emotion_summary(classroom_id)
                await websocket.send_json(data)
                await asyncio.sleep(3)  # 3 seconds between updates for better performance
            except WebSocketDisconnect:
                break
            except Exception as e:
                print(f"Error in emotion websocket: {e}")
                await asyncio.sleep(3)
    except WebSocketDisconnect:
        print(f"WebSocket disconnected for emotion/{classroom_id}")
    except Exception as e:
        print(f"WebSocket error for emotion/{classroom_id}: {e}")
