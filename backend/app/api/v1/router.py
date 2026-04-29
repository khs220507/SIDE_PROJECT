from fastapi import APIRouter

from app.api.v1 import alerts, dashboard, devices, sensor_logs, settings

api_router = APIRouter()
api_router.include_router(devices.router, prefix="/devices", tags=["devices"])
api_router.include_router(sensor_logs.router, prefix="/sensor-logs", tags=["sensor-logs"])
api_router.include_router(alerts.router, prefix="/alerts", tags=["alerts"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])
api_router.include_router(settings.router, prefix="/settings", tags=["settings"])
