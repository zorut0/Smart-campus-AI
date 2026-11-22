from dataclasses import dataclass, field
from typing import Dict, List
from datetime import datetime
import random


@dataclass
class Storage:
    videos: List[str] = field(default_factory=list)
    module1: Dict = field(default_factory=lambda: {
        "last_count": 0,
        "occupancy_status": "normal",
        "processed_videos": 0,
        "last_video": None,
        "average_count": 0.0,
        "peak_count": 0,
        "timeline": [],
    })
    module2: Dict = field(default_factory=lambda: {
        "last_emotions": {},
        "engagement_score": 0.0,
    })
    module3: Dict = field(default_factory=lambda: {
        "risk_level": "Low",
        "last_alert": None,
    })
    module4: Dict = field(default_factory=lambda: {
        "decision": "No recommendation yet",
        "efficiency_score": 0.0,
    })
    module5: Dict = field(default_factory=lambda: {
        "last_response": "",
        "admin_status": "ready",
    })
    alerts: List[Dict] = field(default_factory=list)

    def add_alert(self, message: str, level: str) -> None:
        alert = {
            "message": message,
            "level": level,
            "time": datetime.utcnow().isoformat() + "Z",
        }
        self.alerts.append(alert)
        self.module3["last_alert"] = alert


storage = Storage()


def update_module1(video_id: str, capacity: int, sample_interval_sec: int, sample_count: int) -> Dict:
    timeline = []
    peak = 0
    total = 0
    for index in range(sample_count):
        count = random.randint(0, max(2, capacity + 10))
        status = "overcrowded" if count > capacity else "normal"
        timeline.append({
            "time_sec": index * sample_interval_sec,
            "count": count,
            "status": status,
        })
        peak = max(peak, count)
        total += count

    average = 0.0 if sample_count == 0 else round(total / sample_count, 2)
    overall_status = "overcrowded" if peak > capacity else "normal"
    last_count = timeline[-1]["count"] if timeline else 0

    storage.module1["last_count"] = last_count
    storage.module1["occupancy_status"] = overall_status
    storage.module1["processed_videos"] += 1
    storage.module1["last_video"] = video_id
    storage.module1["average_count"] = average
    storage.module1["peak_count"] = peak
    storage.module1["timeline"] = timeline

    return {
        "video_id": video_id,
        "count": last_count,
        "average_count": average,
        "peak_count": peak,
        "occupancy_status": overall_status,
        "timeline": timeline,
        "steps": [
            "capture_video",
            "detect_persons",
            "count_persons",
            "classify_occupancy",
            "send_to_dashboard",
        ],
    }


def update_module2() -> Dict:
    emotions = {
        "happy": random.randint(5, 20),
        "neutral": random.randint(5, 20),
        "bored": random.randint(1, 10),
        "confused": random.randint(1, 8),
    }
    total = sum(emotions.values())
    engagement = 0.0 if total == 0 else (emotions["happy"] + emotions["neutral"]) / total
    storage.module2["last_emotions"] = emotions
    storage.module2["engagement_score"] = round(engagement * 100, 2)
    return {"emotions": emotions, "engagement_score": storage.module2["engagement_score"]}


def update_module3(crowd_density: float) -> Dict:
    level = "Low"
    if crowd_density > 0.8:
        level = "High"
    elif crowd_density > 0.5:
        level = "Medium"
    storage.module3["risk_level"] = level
    if level != "Low":
        storage.add_alert("Unusual crowd behavior detected", level)
    return {"risk_level": level, "alert": storage.module3["last_alert"]}


def update_module4(current_occupancy: int) -> Dict:
    target = max(10, current_occupancy - random.randint(1, 5))
    decision = f"Reassign 1 class to reduce occupancy to {target}"
    score = round(random.uniform(70, 95), 2)
    storage.module4["decision"] = decision
    storage.module4["efficiency_score"] = score
    return {"decision": decision, "efficiency_score": score}


def update_module5(message: str) -> Dict:
    response = "I am ready to help with campus insights."
    if "alert" in message.lower():
        response = "Current risk level is {}.".format(storage.module3["risk_level"])
    elif "occupancy" in message.lower():
        response = "Last occupancy count is {}.".format(storage.module1["last_count"])
    storage.module5["last_response"] = response
    return {"response": response}


def get_dashboard() -> Dict:
    return {
        "videos": storage.videos,
        "module1": storage.module1,
        "module2": storage.module2,
        "module3": storage.module3,
        "module4": storage.module4,
        "module5": storage.module5,
        "alerts": storage.alerts[-5:],
    }
