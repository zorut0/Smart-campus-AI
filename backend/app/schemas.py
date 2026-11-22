from pydantic import BaseModel
from typing import Optional


class Module1Request(BaseModel):
    video_id: Optional[str] = None
    occupancy_capacity: int = 40
    sample_interval_sec: int = 5
    sample_count: int = 10


class Module2Request(BaseModel):
    video_id: Optional[str] = None


class Module3Request(BaseModel):
    crowd_density: Optional[float] = None


class Module4Request(BaseModel):
    current_occupancy: Optional[int] = None


class Module5Request(BaseModel):
    message: str
