from fastapi import APIRouter
from app.services.crowd_service import predict_crowd
import asyncio
from concurrent.futures import ThreadPoolExecutor

router = APIRouter()
executor = ThreadPoolExecutor(max_workers=4)


@router.get("/crowd/{classroom_id}")
async def crowd_status(classroom_id: str):
    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(executor, predict_crowd, classroom_id)
    return result
