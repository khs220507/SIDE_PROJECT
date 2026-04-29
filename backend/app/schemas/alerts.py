from datetime import datetime

from app.schemas.common import CamelModel


class AlertRead(CamelModel):
    id: int
    device_id: str
    level: str
    type: str
    message: str
    is_acknowledged: bool
    occurred_at: datetime
    acknowledged_at: datetime | None


class AlertList(CamelModel):
    items: list[AlertRead]


class AlertAckRequest(CamelModel):
    user_id: str | None = None


class AlertAckResponse(CamelModel):
    alert_id: int
    is_acknowledged: bool
    acknowledged_at: datetime
