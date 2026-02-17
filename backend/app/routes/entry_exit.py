from fastapi import APIRouter
from app.services.entry_exit_service import get_counts

router = APIRouter()

@router.get("/entry-exit/{classroom_id}")
def entry_exit(classroom_id: str):
    counts = get_counts(classroom_id)
    return {
        "classroom_id": classroom_id,
        "entries": counts["in"],
        "exits": counts["out"],
        "in": counts["in"],  # Keep for backward compatibility
        "out": counts["out"]  # Keep for backward compatibility
    }
