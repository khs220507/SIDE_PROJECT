from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Device, DeviceSetting
from app.db.session import get_db
from app.schemas.devices import DeviceCreate, DeviceList, DeviceRead

router = APIRouter()


@router.get("", response_model=DeviceList)
def list_devices(db: Session = Depends(get_db)) -> DeviceList:
    devices = db.scalars(select(Device).order_by(Device.name)).all()
    return DeviceList(items=devices)


@router.get("/{device_id}", response_model=DeviceRead)
def get_device(device_id: str, db: Session = Depends(get_db)) -> Device:
    device = db.get(Device, device_id)
    if device is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")
    return device


@router.post("", response_model=DeviceRead, status_code=status.HTTP_201_CREATED)
def create_device(payload: DeviceCreate, db: Session = Depends(get_db)) -> Device:
    device = Device(name=payload.name, line_name=payload.line_name, location=payload.location)
    db.add(device)
    db.flush()
    db.add(DeviceSetting(device_id=device.id))
    db.commit()
    db.refresh(device)
    return device
