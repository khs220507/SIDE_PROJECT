from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.models import Device, DeviceSetting, SensorLog
from app.db.session import get_db
from app.schemas.sensor_logs import SensorLogCreate, SensorLogCreateResponse, SensorLogList
from app.services.alerts import build_alert, resolve_status
from app.services.cache import cache_latest_log, push_alert

router = APIRouter()


@router.get("", response_model=SensorLogList)
def list_sensor_logs(
    device_id: Annotated[str | None, Query(alias="deviceId")] = None,
    from_at: Annotated[datetime | None, Query(alias="from")] = None,
    to_at: Annotated[datetime | None, Query(alias="to")] = None,
    page: int = Query(default=1, ge=1),
    page_size: Annotated[int, Query(alias="pageSize", ge=1, le=500)] = 50,
    db: Session = Depends(get_db),
) -> SensorLogList:
    query = select(SensorLog)
    count_query = select(func.count(SensorLog.id))

    filters = []
    if device_id:
        filters.append(SensorLog.device_id == device_id)
    if from_at:
        filters.append(SensorLog.measured_at >= from_at)
    if to_at:
        filters.append(SensorLog.measured_at <= to_at)
    if filters:
        query = query.where(*filters)
        count_query = count_query.where(*filters)

    total_count = db.scalar(count_query) or 0
    items = db.scalars(
        query.order_by(SensorLog.measured_at.desc()).offset((page - 1) * page_size).limit(page_size)
    ).all()
    return SensorLogList(page=page, page_size=page_size, total_count=total_count, items=items)


@router.post("", response_model=SensorLogCreateResponse, status_code=status.HTTP_201_CREATED)
def create_sensor_log(payload: SensorLogCreate, db: Session = Depends(get_db)) -> SensorLogCreateResponse:
    device = db.get(Device, payload.device_id)
    if device is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")

    device_settings = db.scalar(select(DeviceSetting).where(DeviceSetting.device_id == payload.device_id))
    if device_settings is None:
        device_settings = DeviceSetting(device_id=payload.device_id)
        db.add(device_settings)
        db.flush()

    resolved_status = resolve_status(payload.temperature, payload.vibration, device_settings)
    device.status = resolved_status
    device.last_seen_at = payload.measured_at

    log = SensorLog(
        device_id=payload.device_id,
        temperature=payload.temperature,
        vibration=payload.vibration,
        current_amp=payload.current_amp,
        rpm=payload.rpm,
        status=resolved_status,
        measured_at=payload.measured_at,
    )
    db.add(log)
    db.flush()

    alert = build_alert(payload.device_id, payload.temperature, payload.vibration, device_settings, payload.measured_at)
    if alert is not None:
        db.add(alert)
        db.flush()

    db.commit()
    db.refresh(log)
    cache_latest_log(device, log)
    if alert is not None:
        push_alert(alert.id)

    return SensorLogCreateResponse(
        log_id=log.id,
        device_status=resolved_status,
        alert_created=alert is not None,
        alert_id=alert.id if alert else None,
    )
