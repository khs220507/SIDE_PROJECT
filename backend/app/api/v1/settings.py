from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Device, DeviceSetting
from app.db.session import get_db
from app.schemas.settings import DeviceSettingRead, DeviceSettingUpdate

router = APIRouter()


@router.get("/devices/{device_id}", response_model=DeviceSettingRead)
def get_device_settings(device_id: str, db: Session = Depends(get_db)) -> DeviceSetting:
    setting = db.scalar(select(DeviceSetting).where(DeviceSetting.device_id == device_id))
    if setting is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device settings not found")
    return setting


@router.put("/devices/{device_id}", response_model=DeviceSettingRead)
def update_device_settings(device_id: str, payload: DeviceSettingUpdate, db: Session = Depends(get_db)) -> DeviceSetting:
    if db.get(Device, device_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")
    setting = db.scalar(select(DeviceSetting).where(DeviceSetting.device_id == device_id))
    if setting is None:
        setting = DeviceSetting(device_id=device_id)
        db.add(setting)
    setting.temperature_warning = payload.temperature_warning
    setting.temperature_critical = payload.temperature_critical
    setting.vibration_warning = payload.vibration_warning
    setting.vibration_critical = payload.vibration_critical
    setting.offline_seconds = payload.offline_seconds
    db.commit()
    db.refresh(setting)
    return setting
