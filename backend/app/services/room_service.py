import json
import os

SERVICE_DIR = os.path.dirname(__file__)
APP_DIR = os.path.abspath(os.path.join(SERVICE_DIR, ".."))
APP_DATA_DIR = os.path.join(APP_DIR, "data")
ROOMS_FILE = os.path.join(APP_DATA_DIR, "rooms.json")
PROJECT_ROOT = os.path.abspath(os.path.join(SERVICE_DIR, "..", "..", ".."))
PROJECT_DATA_DIR = os.path.join(PROJECT_ROOT, "data")
BACKEND_DIR = os.path.join(PROJECT_ROOT, "backend")
BACKEND_DATA_DIR = os.path.join(BACKEND_DIR, "data")
VIDEO_DIRS = [
    os.path.join(PROJECT_DATA_DIR, "videos"),
    APP_DATA_DIR,
    os.path.join(APP_DATA_DIR, "videos"),
    os.path.join(BACKEND_DATA_DIR, "videos")
]
SUPPORTED_VIDEO_EXTS = {".mp4", ".mov", ".avi", ".mkv"}


def _safe_load_rooms():
    if not os.path.exists(ROOMS_FILE):
        return {}

    with open(ROOMS_FILE, "r") as f:
        data = json.load(f)

    return data if isinstance(data, dict) else {}


def _discover_videos(existing_rooms):
    rooms = {}
    if not any(os.path.isdir(path) for path in VIDEO_DIRS):
        return rooms

    used_filenames = set()
    for info in existing_rooms.values():
        video_path = (info or {}).get("video")
        if not video_path:
            continue
        used_filenames.add(os.path.basename(video_path))

    for video_dir in VIDEO_DIRS:
        if not os.path.isdir(video_dir):
            continue

        for filename in os.listdir(video_dir):
            _, ext = os.path.splitext(filename)
            if ext.lower() not in SUPPORTED_VIDEO_EXTS:
                continue
            if filename in used_filenames:
                continue

            room_id = os.path.splitext(filename)[0]
            relative_path = os.path.relpath(os.path.join(video_dir, filename), PROJECT_ROOT)
            rooms[room_id] = {
                "video": relative_path.replace("\\", "/")
            }

    return rooms


def _resolve_video_path(path_value: str) -> str:
    if os.path.isabs(path_value):
        return path_value

    normalized = path_value.replace("\\", "/")
    candidates = [
        os.path.abspath(os.path.join(PROJECT_ROOT, normalized)),
        os.path.abspath(os.path.join(APP_DIR, normalized)),
        os.path.abspath(os.path.join(BACKEND_DIR, normalized)),
    ]

    if normalized.startswith("data/videos/"):
        alt = "data/" + normalized[len("data/videos/"):]
        candidates.append(os.path.abspath(os.path.join(APP_DIR, alt)))
        candidates.append(os.path.abspath(os.path.join(PROJECT_ROOT, alt)))

    basename = os.path.basename(normalized)
    candidates.append(os.path.abspath(os.path.join(APP_DATA_DIR, basename)))
    candidates.append(os.path.abspath(os.path.join(APP_DATA_DIR, "videos", basename)))
    candidates.append(os.path.abspath(os.path.join(PROJECT_DATA_DIR, "videos", basename)))
    candidates.append(os.path.abspath(os.path.join(BACKEND_DATA_DIR, "videos", basename)))

    for candidate in candidates:
        if os.path.exists(candidate):
            return candidate

    return candidates[0]


def load_rooms(include_discovered: bool = True):
    rooms = _safe_load_rooms()

    if include_discovered:
        discovered = _discover_videos(rooms)
        for room_id, info in discovered.items():
            rooms.setdefault(room_id, info)

    return rooms


def get_room(classroom_id):
    rooms = load_rooms()
    return rooms.get(classroom_id)


def list_rooms():
    return load_rooms()


def get_video_path(classroom_id: str):
    rooms = load_rooms()

    if classroom_id not in rooms:
        # Fallback: allow direct lookup by file stem in data/videos
        fallback_path = None
        for video_dir in VIDEO_DIRS:
            if not os.path.isdir(video_dir):
                continue
            for filename in os.listdir(video_dir):
                stem, ext = os.path.splitext(filename)
                if stem.lower() == classroom_id.lower() and ext.lower() in SUPPORTED_VIDEO_EXTS:
                    fallback_path = os.path.relpath(os.path.join(video_dir, filename), PROJECT_ROOT)
                    fallback_path = fallback_path.replace("\\", "/")
                    break
            if fallback_path:
                break

        if not fallback_path:
            raise ValueError(f"Classroom {classroom_id} not found")

        return _resolve_video_path(fallback_path)

    return _resolve_video_path(rooms[classroom_id]["video"])
