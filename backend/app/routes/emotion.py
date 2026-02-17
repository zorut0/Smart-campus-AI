from fastapi import APIRouter
from app.services.emotion_service import get_emotion_summary
import asyncio
from concurrent.futures import ThreadPoolExecutor

router = APIRouter()
executor = ThreadPoolExecutor(max_workers=4)

@router.get("/emotion/{classroom_id}")
async def emotion_summary(classroom_id: str):
    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(executor, get_emotion_summary, classroom_id)
    return result
