import random
from datetime import datetime


DEVICE_IDS = [
    "7ef16c7d-0cf5-40cc-b320-4ed32d09a001",
    "7ef16c7d-0cf5-40cc-b320-4ed32d09a002",
    "7ef16c7d-0cf5-40cc-b320-4ed32d09a003",
]


def generate_reading(device_id: str) -> dict:
    hot_spike = random.random() > 0.9
    vibration_spike = random.random() > 0.92
    return {
        "deviceId": device_id,
        "temperature": round(random.uniform(55, 76) + (15 if hot_spike else 0), 2),
        "vibration": round(random.uniform(0.6, 2.4) + (1.6 if vibration_spike else 0), 3),
        "currentAmp": round(random.uniform(12, 24), 2),
        "rpm": random.randint(1180, 1620),
        "measuredAt": datetime.utcnow().isoformat(),
    }
