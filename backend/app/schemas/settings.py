from datetime import datetime

from app.schemas.common import CamelModel


class DeviceSettingRead(CamelModel):
    device_id: str
    temperature_warning: float
    temperature_critical: float
    vibration_warning: float
    vibration_critical: float
    offline_seconds: int
    updated_at: datetime


class DeviceSettingUpdate(CamelModel):
    temperature_warning: float
    temperature_critical: float
    vibration_warning: float
    vibration_critical: float
    offline_seconds: int
