from datetime import datetime

from app.schemas.common import CamelModel


class DashboardDevice(CamelModel):
    device_id: str
    name: str
    status: str
    temperature: float | None = None
    vibration: float | None = None
    current_amp: float | None = None
    rpm: int | None = None


class DashboardSummary(CamelModel):
    total_devices: int
    normal_count: int
    warning_count: int
    critical_count: int
    offline_count: int
    unacknowledged_alerts: int
    latest_updated_at: datetime | None
    devices: list[DashboardDevice]


class DeviceSeries(CamelModel):
    device_id: str
    items: list[dict]
