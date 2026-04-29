from datetime import datetime

from app.db.models import Alert, AlertLevel, AlertType, DeviceSetting, DeviceStatus


def resolve_status(temperature: float, vibration: float, settings: DeviceSetting) -> str:
    if temperature >= float(settings.temperature_critical) or vibration >= float(settings.vibration_critical):
        return DeviceStatus.CRITICAL
    if temperature >= float(settings.temperature_warning) or vibration >= float(settings.vibration_warning):
        return DeviceStatus.WARNING
    return DeviceStatus.NORMAL


def build_alert(device_id: str, temperature: float, vibration: float, settings: DeviceSetting, measured_at: datetime) -> Alert | None:
    if temperature >= float(settings.temperature_critical):
        return Alert(
            device_id=device_id,
            level=AlertLevel.CRITICAL,
            type=AlertType.TEMPERATURE_HIGH,
            message=f"Temperature critical threshold exceeded: {temperature:.2f}",
            occurred_at=measured_at,
        )
    if vibration >= float(settings.vibration_critical):
        return Alert(
            device_id=device_id,
            level=AlertLevel.CRITICAL,
            type=AlertType.VIBRATION_HIGH,
            message=f"Vibration critical threshold exceeded: {vibration:.3f}",
            occurred_at=measured_at,
        )
    if temperature >= float(settings.temperature_warning):
        return Alert(
            device_id=device_id,
            level=AlertLevel.WARNING,
            type=AlertType.TEMPERATURE_HIGH,
            message=f"Temperature warning threshold exceeded: {temperature:.2f}",
            occurred_at=measured_at,
        )
    if vibration >= float(settings.vibration_warning):
        return Alert(
            device_id=device_id,
            level=AlertLevel.WARNING,
            type=AlertType.VIBRATION_HIGH,
            message=f"Vibration warning threshold exceeded: {vibration:.3f}",
            occurred_at=measured_at,
        )
    return None
