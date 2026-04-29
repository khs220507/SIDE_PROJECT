from datetime import datetime

from app.schemas.common import CamelModel


class DeviceCreate(CamelModel):
    name: str
    line_name: str
    location: str | None = None


class DeviceRead(CamelModel):
    id: str
    name: str
    line_name: str
    location: str | None
    status: str
    last_seen_at: datetime | None


class DeviceList(CamelModel):
    items: list[DeviceRead]
