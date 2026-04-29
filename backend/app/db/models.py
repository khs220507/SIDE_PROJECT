from datetime import datetime
from enum import StrEnum
from uuid import uuid4

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class DeviceStatus(StrEnum):
    NORMAL = "NORMAL"
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"
    OFFLINE = "OFFLINE"


class AlertLevel(StrEnum):
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"


class AlertType(StrEnum):
    TEMPERATURE_HIGH = "TEMPERATURE_HIGH"
    VIBRATION_HIGH = "VIBRATION_HIGH"
    DEVICE_OFFLINE = "DEVICE_OFFLINE"


class UserRole(StrEnum):
    ADMIN = "ADMIN"
    OPERATOR = "OPERATOR"


class Device(Base):
    __tablename__ = "devices"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    line_name: Mapped[str] = mapped_column(String(100), nullable=False)
    location: Mapped[str | None] = mapped_column(String(100))
    status: Mapped[str] = mapped_column(String(20), nullable=False, default=DeviceStatus.NORMAL)
    last_seen_at: Mapped[datetime | None] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now())

    logs: Mapped[list["SensorLog"]] = relationship(back_populates="device")
    alerts: Mapped[list["Alert"]] = relationship(back_populates="device")
    settings: Mapped["DeviceSetting"] = relationship(back_populates="device", uselist=False)


class SensorLog(Base):
    __tablename__ = "sensor_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    device_id: Mapped[str] = mapped_column(String(36), ForeignKey("devices.id"), nullable=False, index=True)
    temperature: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False)
    vibration: Mapped[float] = mapped_column(Numeric(6, 3), nullable=False)
    current_amp: Mapped[float] = mapped_column(Numeric(6, 2), nullable=False)
    rpm: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False)
    measured_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now())

    device: Mapped[Device] = relationship(back_populates="logs")


class Alert(Base):
    __tablename__ = "alerts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    device_id: Mapped[str] = mapped_column(String(36), ForeignKey("devices.id"), nullable=False, index=True)
    level: Mapped[str] = mapped_column(String(20), nullable=False)
    type: Mapped[str] = mapped_column(String(50), nullable=False)
    message: Mapped[str] = mapped_column(String(255), nullable=False)
    is_acknowledged: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    acknowledged_by: Mapped[str | None] = mapped_column(String(36), ForeignKey("users.id"))
    occurred_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)
    acknowledged_at: Mapped[datetime | None] = mapped_column(DateTime)

    device: Mapped[Device] = relationship(back_populates="alerts")


class DeviceSetting(Base):
    __tablename__ = "device_settings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    device_id: Mapped[str] = mapped_column(String(36), ForeignKey("devices.id"), nullable=False, unique=True)
    temperature_warning: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False, default=70)
    temperature_critical: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False, default=85)
    vibration_warning: Mapped[float] = mapped_column(Numeric(6, 3), nullable=False, default=2.0)
    vibration_critical: Mapped[float] = mapped_column(Numeric(6, 3), nullable=False, default=3.5)
    offline_seconds: Mapped[int] = mapped_column(Integer, nullable=False, default=30)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now(), onupdate=func.now())

    device: Mapped[Device] = relationship(back_populates="settings")


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    username: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    display_name: Mapped[str] = mapped_column(String(100), nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False, default=UserRole.OPERATOR)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now())
