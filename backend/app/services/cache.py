import json
from datetime import datetime

from app.core.redis import redis_client, safe_redis_call
from app.db.models import Device, SensorLog


@safe_redis_call()
def cache_latest_log(device: Device, log: SensorLog) -> None:
    key = f"device:{device.id}:latest"
    redis_client.hset(
        key,
        mapping={
            "deviceId": device.id,
            "name": device.name,
            "status": log.status,
            "temperature": str(float(log.temperature)),
            "vibration": str(float(log.vibration)),
            "currentAmp": str(float(log.current_amp)),
            "rpm": str(log.rpm),
            "measuredAt": log.measured_at.isoformat(),
        },
    )
    redis_client.set(f"device:{device.id}:status", log.status)
    redis_client.delete("dashboard:summary")


@safe_redis_call()
def push_alert(alert_id: int) -> None:
    redis_client.lpush("alerts:queue", str(alert_id))


@safe_redis_call(default=None)
def get_dashboard_summary_cache() -> dict | None:
    value = redis_client.get("dashboard:summary")
    return json.loads(value) if value else None


@safe_redis_call()
def set_dashboard_summary_cache(summary: dict) -> None:
    redis_client.setex("dashboard:summary", 3, json.dumps(summary, default=_json_default))


def _json_default(value):
    if isinstance(value, datetime):
        return value.isoformat()
    return value
