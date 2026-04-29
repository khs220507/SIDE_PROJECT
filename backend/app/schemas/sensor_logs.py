from datetime import datetime

from app.schemas.common import CamelModel


class SensorLogCreate(CamelModel):
    device_id: str
    temperature: float
    vibration: float
    current_amp: float
    rpm: int
    measured_at: datetime


class SensorLogRead(CamelModel):
    id: int
    device_id: str
    temperature: float
    vibration: float
    current_amp: float
    rpm: int
    status: str
    measured_at: datetime


class SensorLogList(CamelModel):
    page: int
    page_size: int
    total_count: int
    items: list[SensorLogRead]


class SensorLogCreateResponse(CamelModel):
    log_id: int
    device_status: str
    alert_created: bool
    alert_id: int | None = None
