from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Alert
from app.db.session import get_db
from app.schemas.alerts import AlertAckRequest, AlertAckResponse, AlertList

router = APIRouter()


@router.get("", response_model=AlertList)
def list_alerts(
    device_id: Annotated[str | None, Query(alias="deviceId")] = None,
    level: str | None = None,
    unacknowledged: bool | None = None,
    db: Session = Depends(get_db),
) -> AlertList:
    query = select(Alert)
    filters = []
    if device_id:
        filters.append(Alert.device_id == device_id)
    if level:
        filters.append(Alert.level == level)
    if unacknowledged is not None:
        filters.append(Alert.is_acknowledged.is_(not unacknowledged))
    if filters:
        query = query.where(*filters)
    items = db.scalars(query.order_by(Alert.occurred_at.desc()).limit(200)).all()
    return AlertList(items=items)


@router.post("/{alert_id}/ack", response_model=AlertAckResponse)
def acknowledge_alert(alert_id: int, payload: AlertAckRequest, db: Session = Depends(get_db)) -> AlertAckResponse:
    alert = db.get(Alert, alert_id)
    if alert is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")
    alert.is_acknowledged = True
    alert.acknowledged_by = payload.user_id
    alert.acknowledged_at = datetime.utcnow()
    db.commit()
    db.refresh(alert)
    return AlertAckResponse(alert_id=alert.id, is_acknowledged=alert.is_acknowledged, acknowledged_at=alert.acknowledged_at)
