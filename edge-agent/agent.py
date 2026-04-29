import os
import time

import httpx

from sensors import DEVICE_IDS, generate_reading


API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000/api/v1").rstrip("/")
INTERVAL_SECONDS = float(os.getenv("INTERVAL_SECONDS", "2"))


def main() -> None:
    with httpx.Client(timeout=5) as client:
        while True:
            for device_id in DEVICE_IDS:
                payload = generate_reading(device_id)
                try:
                    response = client.post(f"{API_BASE_URL}/sensor-logs", json=payload)
                    response.raise_for_status()
                    print(f"sent {device_id}: {response.json()}", flush=True)
                except httpx.HTTPError as exc:
                    print(f"failed {device_id}: {exc}", flush=True)
            time.sleep(INTERVAL_SECONDS)


if __name__ == "__main__":
    main()
