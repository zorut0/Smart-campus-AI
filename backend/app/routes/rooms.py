from fastapi import APIRouter
from app.services.room_service import list_rooms, get_room

router = APIRouter()


@router.get("/rooms")
def get_rooms():
    return list_rooms()


@router.get("/rooms/{classroom_id}")
def get_room_info(classroom_id: str):
    room = get_room(classroom_id)
    if room:
        return room
    return {"error": "Room not found"}
