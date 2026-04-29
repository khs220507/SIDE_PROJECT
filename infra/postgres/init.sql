CREATE TABLE IF NOT EXISTS devices (
  id VARCHAR(36) PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  line_name VARCHAR(100) NOT NULL,
  location VARCHAR(100),
  status VARCHAR(20) NOT NULL,
  last_seen_at TIMESTAMP,
  created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS users (
  id VARCHAR(36) PRIMARY KEY,
  username VARCHAR(50) UNIQUE NOT NULL,
  display_name VARCHAR(100) NOT NULL,
  role VARCHAR(20) NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS sensor_logs (
  id SERIAL PRIMARY KEY,
  device_id VARCHAR(36) NOT NULL REFERENCES devices(id),
  temperature NUMERIC(5, 2) NOT NULL,
  vibration NUMERIC(6, 3) NOT NULL,
  current_amp NUMERIC(6, 2) NOT NULL,
  rpm INTEGER NOT NULL,
  status VARCHAR(20) NOT NULL,
  measured_at TIMESTAMP NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS ix_sensor_logs_device_id ON sensor_logs(device_id);
CREATE INDEX IF NOT EXISTS ix_sensor_logs_measured_at ON sensor_logs(measured_at);

CREATE TABLE IF NOT EXISTS alerts (
  id SERIAL PRIMARY KEY,
  device_id VARCHAR(36) NOT NULL REFERENCES devices(id),
  level VARCHAR(20) NOT NULL,
  type VARCHAR(50) NOT NULL,
  message VARCHAR(255) NOT NULL,
  is_acknowledged BOOLEAN NOT NULL DEFAULT FALSE,
  acknowledged_by VARCHAR(36) REFERENCES users(id),
  occurred_at TIMESTAMP NOT NULL,
  acknowledged_at TIMESTAMP
);

CREATE INDEX IF NOT EXISTS ix_alerts_device_id ON alerts(device_id);
CREATE INDEX IF NOT EXISTS ix_alerts_occurred_at ON alerts(occurred_at);

CREATE TABLE IF NOT EXISTS device_settings (
  id SERIAL PRIMARY KEY,
  device_id VARCHAR(36) UNIQUE NOT NULL REFERENCES devices(id),
  temperature_warning NUMERIC(5, 2) NOT NULL,
  temperature_critical NUMERIC(5, 2) NOT NULL,
  vibration_warning NUMERIC(6, 3) NOT NULL,
  vibration_critical NUMERIC(6, 3) NOT NULL,
  offline_seconds INTEGER NOT NULL,
  updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

INSERT INTO devices (id, name, line_name, location, status, created_at)
VALUES
  ('7ef16c7d-0cf5-40cc-b320-4ed32d09a001', 'Press Machine 01', 'Line A', 'Factory 1', 'NORMAL', NOW()),
  ('7ef16c7d-0cf5-40cc-b320-4ed32d09a002', 'Conveyor Motor 02', 'Line A', 'Factory 1', 'NORMAL', NOW()),
  ('7ef16c7d-0cf5-40cc-b320-4ed32d09a003', 'CNC Spindle 03', 'Line B', 'Factory 2', 'NORMAL', NOW())
ON CONFLICT (id) DO NOTHING;

INSERT INTO device_settings (
  device_id,
  temperature_warning,
  temperature_critical,
  vibration_warning,
  vibration_critical,
  offline_seconds,
  updated_at
)
VALUES
  ('7ef16c7d-0cf5-40cc-b320-4ed32d09a001', 70.0, 85.0, 2.0, 3.5, 30, NOW()),
  ('7ef16c7d-0cf5-40cc-b320-4ed32d09a002', 68.0, 82.0, 1.8, 3.2, 30, NOW()),
  ('7ef16c7d-0cf5-40cc-b320-4ed32d09a003', 72.0, 88.0, 2.2, 3.8, 30, NOW())
ON CONFLICT (device_id) DO NOTHING;

INSERT INTO users (id, username, display_name, role, created_at)
VALUES ('6bda12cc-cd4f-4528-87f0-81b92e2b0011', 'operator', 'Default Operator', 'OPERATOR', NOW())
ON CONFLICT (username) DO NOTHING;
