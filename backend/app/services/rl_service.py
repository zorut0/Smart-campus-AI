import random
from app.services.people_service import get_people_count
from app.services.crowd_service import predict_crowd
from app.services.emotion_service import get_emotion_summary


ACTIONS = {
    0: "NO_ACTION",
    1: "AC_ON",
    2: "LIGHTS_OFF",
    3: "SECURITY_ALERT",
    4: "REALLOCATE_ROOM"
}


def _compute_emotion_score(summary):
    """Calculate weighted emotion score (0-1, higher is better)"""
    if not isinstance(summary, dict):
        return 0.5
    
    emotions = summary.get("emotions", {})
    if not emotions or not isinstance(emotions, dict):
        return 0.5

    total = sum(emotions.values())
    if total <= 0:
        return 0.5  # neutral default

    # Weighted scoring: positive emotions get higher weight
    score = (
        emotions.get("happy", 0) * 1.0 +
        emotions.get("neutral", 0) * 0.7 +
        emotions.get("surprise", 0) * 0.5 +
        emotions.get("sad", 0) * 0.2 +
        emotions.get("fear", 0) * 0.1 +
        emotions.get("angry", 0) * 0.0 +
        emotions.get("disgust", 0) * 0.0
    ) / total
    
    return round(score, 3)


def _normalize_crowd_level(crowd_status):
    if not crowd_status:
        return 1

    status = str(crowd_status).lower()
    if "over" in status:
        return 2
    if "normal" in status:
        return 1
    if "low" in status:
        return 0
    return 1


def compute_state(classroom_id):
    """
    Build RL state from existing modules
    """
    people = get_people_count(classroom_id)
    crowd = predict_crowd(classroom_id)
    emotion_summary = get_emotion_summary(classroom_id)

    crowd_status = crowd.get("status") if isinstance(crowd, dict) else crowd
    crowd_val = _normalize_crowd_level(crowd_status)
    emotion_score = _compute_emotion_score(emotion_summary)

    state = [people, crowd_val, emotion_score]
    return state


def simple_policy(state):
    """
    Simple rule-based RL decision logic
    """
    people, crowd, emotion = state

    # Overcrowded
    if crowd == 2:
        return 3  # SECURITY_ALERT

    # Many people, turn AC on
    if people > 25:
        return 1  # AC_ON

    # Low occupancy, save energy
    if people < 10:
        return 2  # LIGHTS_OFF

    # Negative emotions
    if emotion < 0.4:
        return 4  # REALLOCATE_ROOM

    return 0  # NO_ACTION


def get_rl_decision(classroom_id):
    state = compute_state(classroom_id)
    action_id = simple_policy(state)

    return {
        "classroom_id": classroom_id,
        "people_count": state[0],
        "crowd_level": state[1],
        "emotion_score": state[2],
        "action": ACTIONS[action_id],
        "rl_action": ACTIONS[action_id],  # Alternative field name
        "state": {
            "people": state[0],
            "crowd_level": state[1],
            "emotion_score": state[2]
        }
    }
