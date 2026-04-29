from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_device_and_sensor_log() -> None:
    created = client.post(
        "/api/v1/devices",
        json={"name": "Test Press", "lineName": "Line T", "location": "Lab"},
    )
    assert created.status_code == 201
    device_id = created.json()["id"]

    log = client.post(
        "/api/v1/sensor-logs",
        json={
            "deviceId": device_id,
            "temperature": 91.2,
            "vibration": 1.2,
            "currentAmp": 18.7,
            "rpm": 1420,
            "measuredAt": "2026-04-28T09:15:30",
        },
    )
    assert log.status_code == 201
    assert log.json()["deviceStatus"] == "CRITICAL"
    assert log.json()["alertCreated"] is True

    summary = client.get("/api/v1/dashboard/summary")
    assert summary.status_code == 200
    assert summary.json()["totalDevices"] >= 1
