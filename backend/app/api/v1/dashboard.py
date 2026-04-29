from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.models import Alert, Device, DeviceStatus, SensorLog
from app.db.session import get_db
from app.schemas.dashboard import DashboardDevice, DashboardSummary, DeviceSeries
from app.services.cache import get_dashboard_summary_cache, set_dashboard_summary_cache

router = APIRouter()


@router.get("/summary", response_model=DashboardSummary)
def get_dashboard_summary(db: Session = Depends(get_db)):
    cached = get_dashboard_summary_cache()
    if cached is not None:
        return cached

    devices = db.scalars(select(Device).order_by(Device.name)).all()
    latest_updated_at = None
    dashboard_devices: list[DashboardDevice] = []

    for device in devices:
        latest_log = db.scalar(
            select(SensorLog)
            .where(SensorLog.device_id == device.id)
            .order_by(SensorLog.measured_at.desc())
            .limit(1)
        )
        if latest_log and (latest_updated_at is None or latest_log.measured_at > latest_updated_at):
            latest_updated_at = latest_log.measured_at
        dashboard_devices.append(
            DashboardDevice(
                device_id=device.id,
                name=device.name,
                status=device.status,
                temperature=float(latest_log.temperature) if latest_log else None,
                vibration=float(latest_log.vibration) if latest_log else None,
                current_amp=float(latest_log.current_amp) if latest_log else None,
                rpm=latest_log.rpm if latest_log else None,
            )
        )

    summary = DashboardSummary(
        total_devices=len(devices),
        normal_count=sum(1 for device in devices if device.status == DeviceStatus.NORMAL),
        warning_count=sum(1 for device in devices if device.status == DeviceStatus.WARNING),
        critical_count=sum(1 for device in devices if device.status == DeviceStatus.CRITICAL),
        offline_count=sum(1 for device in devices if device.status == DeviceStatus.OFFLINE),
        unacknowledged_alerts=db.scalar(select(func.count(Alert.id)).where(Alert.is_acknowledged.is_(False))) or 0,
        latest_updated_at=latest_updated_at,
        devices=dashboard_devices,
    )
    set_dashboard_summary_cache(summary.model_dump(by_alias=True))
    return summary


@router.get("/devices/{device_id}/series", response_model=DeviceSeries)
def get_device_series(device_id: str, limit: int = Query(default=100, ge=1, le=1000), db: Session = Depends(get_db)) -> DeviceSeries:
    logs = db.scalars(
        select(SensorLog).where(SensorLog.device_id == device_id).order_by(SensorLog.measured_at.desc()).limit(limit)
    ).all()
    items = [
        {
            "measuredAt": log.measured_at,
            "temperature": float(log.temperature),
            "vibration": float(log.vibration),
            "currentAmp": float(log.current_amp),
            "rpm": log.rpm,
            "status": log.status,
        }
        for log in reversed(logs)
    ]
    return DeviceSeries(device_id=device_id, items=items)
