from fastapi import APIRouter, BackgroundTasks
from app.services.people_service import get_people_count
import asyncio
from concurrent.futures import ThreadPoolExecutor

router = APIRouter()
executor = ThreadPoolExecutor(max_workers=4)

@router.get("/people/{classroom_id}")
async def people_count(classroom_id: str):
    # Run in thread pool to avoid blocking
    loop = asyncio.get_event_loop()
    count = await loop.run_in_executor(executor, get_people_count, classroom_id)

    return {
        "classroom_id": classroom_id,
        "people_count": count,
        "count": count  # Alternative field name for compatibility
    }
