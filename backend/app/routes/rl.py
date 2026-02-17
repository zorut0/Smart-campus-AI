from fastapi import APIRouter
from app.services.rl_service import get_rl_decision
import asyncio
from concurrent.futures import ThreadPoolExecutor

router = APIRouter()
executor = ThreadPoolExecutor(max_workers=4)

@router.get("/rl/{classroom_id}")
async def rl_decision(classroom_id: str):
    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(executor, get_rl_decision, classroom_id)
    return result
