# EdgePulse Monitor

## 1. 프로젝트 개요

| 항목 | 내용 |
|---|---|
| 프로젝트명 | EdgePulse Monitor |
| 주제 | 스마트팩토리 Edge IoT 설비 상태 모니터링 시스템 |
| 한 줄 소개 | 공장 설비의 센서 데이터를 Edge Agent가 수집하고, FastAPI 서버와 WPF 대시보드에서 실시간 관제하는 Windows 네이티브 운영 모니터링 PoC |
| 개발 기간 | 5일 |
| 개발 인원 | 1명 |
| 목적 | C#/WPF, Python/FastAPI, Docker, PostgreSQL, Redis, Edge-Cloud 구조를 한 번에 설명할 수 있는 포트폴리오 프로젝트 |

### 추천 주제 선정

추천 주제는 **스마트팩토리 Edge IoT 설비 모니터링 시스템**이다.

이유는 다음과 같다.

| 채용 키워드 | 프로젝트 반영 방식 |
|---|---|
| C#/WPF 기반 Windows 네이티브 애플리케이션 | 현장 운영자가 사용하는 Windows 대시보드 클라이언트 구현 |
| Python / FastAPI / Docker | 센서 데이터 수집 API, 대시보드 API, Docker 기반 실행 환경 구성 |
| API / gRPC 연동 | 5일 범위에서는 REST API를 핵심으로 구현하고, gRPC는 확장 구조로 문서화 |
| Edge-Cloud 구조 | Edge Agent가 센서 데이터를 생성/수집하고 Cloud API 서버로 전송 |
| 운영 대시보드 | WPF 실시간 설비 상태판, 알람, 로그, 차트 구현 |
| 데이터 시각화 | 온도, 진동, 전류 등 센서 시계열 차트 |
| PostgreSQL | 장비, 센서 로그, 알람, 사용자 설정 저장 |
| Redis | 최신 센서값 캐시, 알람 큐, 대시보드 요약 캐시 |
| CI/CD | GitHub Actions로 백엔드 테스트, Docker 이미지 빌드 흐름 구성 |
| AWS / GCP | AWS ECS 또는 EC2 배포 구조 제안 |
| 시스템 안정성 | 헬스체크, 알람 임계치, 장애 상태 표시, 캐시 fallback 설계 |
| IoT / 센서 데이터 | Edge Agent가 설비 센서 데이터를 주기적으로 전송 |
| 정부과제 / PoC | 제조 현장 설비 이상 감지 PoC 형태로 설명 가능 |

---

## 2. 핵심 기능

| 기능 | 설명 | 구현 범위 |
|---|---|---|
| 실시간 센서 데이터 수집 | Edge Agent가 설비별 온도, 진동, 전류, 가동 상태 데이터를 주기적으로 API 서버로 전송 | Python 시뮬레이터 또는 백그라운드 워커 |
| 설비 상태 모니터링 | WPF 대시보드에서 전체 설비 상태를 정상, 주의, 위험, 오프라인으로 표시 | 카드형 상태판 |
| 차트 시각화 | 장비별 최근 센서 로그를 라인 차트로 표시 | LiveCharts2 또는 OxyPlot 사용 |
| 알람 시스템 | 임계치 초과 시 알람 생성 및 미확인 알람 표시 | 온도/진동 기준 룰 적용 |
| 로그 조회 | 기간, 장비, 센서 타입 기준으로 센서 로그 조회 | 페이지네이션 적용 |
| API 서버 연동 | WPF 클라이언트가 FastAPI REST API를 호출해 데이터 표시 | HttpClient 기반 |
| Redis 캐시 처리 | 최신 센서값과 대시보드 요약 정보를 Redis에 저장 | 조회 성능 개선 |
| 사용자 설정 | 장비별 알람 임계치 설정 | PostgreSQL 저장 |

---

## 3. 시스템 아키텍처

### 전체 구조

```text
+---------------------------+
| WPF Client                |
| - MVVM                    |
| - Dashboard UI            |
| - Chart / Alert / Logs    |
+-------------+-------------+
              |
              | REST API
              v
+-------------+-------------+
| FastAPI Backend           |
| - Device API              |
| - Sensor Log API          |
| - Alert API               |
| - Dashboard Summary API   |
+------+------+-------------+
       |      |
       |      +------------------+
       |                         |
       v                         v
+------+-------+          +------+------+
| PostgreSQL   |          | Redis       |
| - devices    |          | latest data |
| - logs       |          | alert queue |
| - alerts     |          | summary     |
| - settings   |          +-------------+
+--------------+
```

### Edge-Cloud 구조

```text
+-----------------------------+        HTTP POST /api/v1/sensor-logs
| Edge Device / Edge Agent     | ------------------------------------+
| - Factory line PC            |                                     |
| - Sensor simulator           |                                     v
| - Temperature/Vibration data |                         +-----------+-----------+
+-----------------------------+                         | Cloud API Server      |
                                                        | FastAPI on Docker     |
                                                        +-----------+-----------+
                                                                    |
                                           +------------------------+------------------------+
                                           |                                                 |
                                           v                                                 v
                                  +--------+--------+                              +---------+--------+
                                  | PostgreSQL      |                              | Redis            |
                                  | Historical data |                              | Latest status    |
                                  +-----------------+                              +------------------+
```

### 런타임 흐름

1. Edge Agent가 2초마다 센서 데이터를 생성한다.
2. FastAPI의 `POST /api/v1/sensor-logs`로 데이터를 전송한다.
3. 서버는 PostgreSQL에 원본 로그를 저장한다.
4. 서버는 Redis에 장비별 최신 센서값을 갱신한다.
5. 임계치를 초과하면 alerts 테이블에 알람을 생성하고 Redis 알람 큐에 추가한다.
6. WPF 클라이언트는 2~5초 간격으로 dashboard API를 호출해 UI를 갱신한다.

---

## 4. 기술 스택 선정 이유

### Frontend: C# / WPF / MVVM

| 기술 | 선정 이유 |
|---|---|
| C# | Windows 네이티브 앱 개발과 채용공고의 핵심 기술에 직접 부합 |
| WPF | 제조/설비/관제 환경에서 데스크톱 운영 도구를 만들기 적합 |
| MVVM | View, ViewModel, Model을 분리해 유지보수성과 테스트 가능성 확보 |
| LiveCharts2 또는 OxyPlot | 실시간 센서 데이터 차트 구현에 적합 |

### Backend 선택: FastAPI 추천

백엔드는 **FastAPI(Python)** 를 추천한다.

| 선택지 | 판단 |
|---|---|
| FastAPI | 채용공고의 Python/FastAPI 키워드와 직접 매칭되고, IoT 데이터 수집 API를 빠르게 구현 가능 |
| ASP.NET Core Web API | C# 생태계 통일성은 좋지만, 이번 공고의 Python/FastAPI/Docker 키워드 어필력이 줄어듦 |

FastAPI를 선택하는 이유는 다음과 같다.

| 이유 | 설명 |
|---|---|
| 빠른 개발 | 5일 프로젝트에서 API, Swagger, 데이터 검증을 빠르게 구성 가능 |
| Python 생태계 | 센서 데이터 처리, 이상 탐지, Edge AI 확장에 유리 |
| 자동 문서화 | Swagger UI로 면접 시 API 구조를 바로 시연 가능 |
| Docker 친화성 | 경량 API 서버로 컨테이너 배포 구성이 단순 |

### Database / Infra

| 기술 | 선정 이유 |
|---|---|
| PostgreSQL | 장비, 센서 로그, 알람처럼 관계가 명확한 운영 데이터를 안정적으로 저장 |
| Redis | 최신 센서값, 대시보드 요약, 알람 큐처럼 빠른 조회가 필요한 데이터에 적합 |
| Docker | 개발 환경 재현성 확보, PostgreSQL/Redis/API를 한 번에 실행 |
| GitHub Actions | 테스트, Docker 이미지 빌드, 배포 자동화 경험을 보여줄 수 있음 |
| AWS | EC2 또는 ECS 기반으로 PoC 배포 구조를 설명하기 쉬움 |

---

## 5. 폴더 구조

```text
edgepulse-monitor/
 ├─ frontend/
 │   └─ EdgePulse.Monitor.Wpf/
 │       ├─ Views/
 │       ├─ ViewModels/
 │       ├─ Models/
 │       ├─ Services/
 │       ├─ Commands/
 │       └─ App.xaml
 │
 ├─ backend/
 │   ├─ app/
 │   │   ├─ main.py
 │   │   ├─ api/
 │   │   │   └─ v1/
 │   │   │       ├─ devices.py
 │   │   │       ├─ sensor_logs.py
 │   │   │       ├─ alerts.py
 │   │   │       └─ dashboard.py
 │   │   ├─ core/
 │   │   │   ├─ config.py
 │   │   │   └─ redis.py
 │   │   ├─ db/
 │   │   │   ├─ session.py
 │   │   │   └─ models.py
 │   │   ├─ schemas/
 │   │   └─ services/
 │   ├─ tests/
 │   ├─ Dockerfile
 │   └─ requirements.txt
 │
 ├─ edge-agent/
 │   ├─ agent.py
 │   ├─ sensors.py
 │   └─ config.example.json
 │
 ├─ infra/
 │   ├─ docker-compose.yml
 │   ├─ postgres/
 │   │   └─ init.sql
 │   └─ nginx/
 │
 ├─ .github/
 │   └─ workflows/
 │       └─ ci.yml
 │
 ├─ docs/
 │   ├─ architecture.md
 │   ├─ api.md
 │   └─ portfolio-script.md
 │
 └─ README.md
```

---

## 6. DB 설계

### ERD 요약

```text
users 1 --- N alerts
devices 1 --- N sensor_logs
devices 1 --- N alerts
devices 1 --- 1 device_settings
```

### `devices`

| 컬럼 | 타입 | 제약 | 설명 |
|---|---|---|---|
| id | UUID | PK | 장비 ID |
| name | VARCHAR(100) | NOT NULL | 장비명 |
| line_name | VARCHAR(100) | NOT NULL | 생산 라인명 |
| location | VARCHAR(100) | NULL | 설치 위치 |
| status | VARCHAR(20) | NOT NULL | NORMAL, WARNING, CRITICAL, OFFLINE |
| last_seen_at | TIMESTAMP | NULL | 마지막 데이터 수신 시간 |
| created_at | TIMESTAMP | NOT NULL | 등록일 |

### `sensor_logs`

| 컬럼 | 타입 | 제약 | 설명 |
|---|---|---|---|
| id | BIGSERIAL | PK | 센서 로그 ID |
| device_id | UUID | FK | 장비 ID |
| temperature | NUMERIC(5,2) | NOT NULL | 온도 |
| vibration | NUMERIC(6,3) | NOT NULL | 진동 |
| current_amp | NUMERIC(6,2) | NOT NULL | 전류 |
| rpm | INTEGER | NOT NULL | 회전수 |
| status | VARCHAR(20) | NOT NULL | 수집 시점 장비 상태 |
| measured_at | TIMESTAMP | NOT NULL | 측정 시각 |
| created_at | TIMESTAMP | NOT NULL | 서버 저장 시각 |

### `alerts`

| 컬럼 | 타입 | 제약 | 설명 |
|---|---|---|---|
| id | BIGSERIAL | PK | 알람 ID |
| device_id | UUID | FK | 장비 ID |
| level | VARCHAR(20) | NOT NULL | WARNING, CRITICAL |
| type | VARCHAR(50) | NOT NULL | TEMPERATURE_HIGH, VIBRATION_HIGH, DEVICE_OFFLINE |
| message | VARCHAR(255) | NOT NULL | 알람 메시지 |
| is_acknowledged | BOOLEAN | NOT NULL | 확인 여부 |
| acknowledged_by | UUID | FK, NULL | 확인 사용자 |
| occurred_at | TIMESTAMP | NOT NULL | 발생 시각 |
| acknowledged_at | TIMESTAMP | NULL | 확인 시각 |

### `device_settings`

| 컬럼 | 타입 | 제약 | 설명 |
|---|---|---|---|
| id | BIGSERIAL | PK | 설정 ID |
| device_id | UUID | FK, UNIQUE | 장비 ID |
| temperature_warning | NUMERIC(5,2) | NOT NULL | 온도 주의 임계치 |
| temperature_critical | NUMERIC(5,2) | NOT NULL | 온도 위험 임계치 |
| vibration_warning | NUMERIC(6,3) | NOT NULL | 진동 주의 임계치 |
| vibration_critical | NUMERIC(6,3) | NOT NULL | 진동 위험 임계치 |
| offline_seconds | INTEGER | NOT NULL | 오프라인 판단 기준 |
| updated_at | TIMESTAMP | NOT NULL | 수정일 |

### `users`

| 컬럼 | 타입 | 제약 | 설명 |
|---|---|---|---|
| id | UUID | PK | 사용자 ID |
| username | VARCHAR(50) | UNIQUE, NOT NULL | 로그인 ID |
| display_name | VARCHAR(100) | NOT NULL | 표시 이름 |
| role | VARCHAR(20) | NOT NULL | ADMIN, OPERATOR |
| created_at | TIMESTAMP | NOT NULL | 생성일 |

---

## 7. API 설계

Base URL:

```text
http://localhost:8000/api/v1
```

### API 목록

| Method | Endpoint | 설명 | WPF 사용 화면 |
|---|---|---|---|
| GET | `/devices` | 장비 목록 조회 | 대시보드, 장비 목록 |
| GET | `/devices/{device_id}` | 장비 상세 조회 | 장비 상세 |
| POST | `/devices` | 장비 등록 | 설정 |
| GET | `/sensor-logs` | 센서 로그 조회 | 로그 화면 |
| POST | `/sensor-logs` | 센서 데이터 수집 | Edge Agent |
| GET | `/alerts` | 알람 목록 조회 | 알람 패널 |
| POST | `/alerts/{alert_id}/ack` | 알람 확인 처리 | 알람 패널 |
| GET | `/dashboard/summary` | 대시보드 요약 조회 | 메인 대시보드 |
| GET | `/dashboard/devices/{device_id}/series` | 장비별 차트 데이터 조회 | 장비 상세 |
| GET | `/settings/devices/{device_id}` | 장비 임계치 조회 | 설정 |
| PUT | `/settings/devices/{device_id}` | 장비 임계치 수정 | 설정 |

### `GET /devices`

응답 예시:

```json
{
  "items": [
    {
      "id": "7ef16c7d-0cf5-40cc-b320-4ed32d09a001",
      "name": "Press Machine 01",
      "lineName": "Line A",
      "location": "Factory 1",
      "status": "NORMAL",
      "lastSeenAt": "2026-04-28T09:15:30"
    }
  ]
}
```

### `POST /sensor-logs`

요청 예시:

```json
{
  "deviceId": "7ef16c7d-0cf5-40cc-b320-4ed32d09a001",
  "temperature": 73.4,
  "vibration": 2.31,
  "currentAmp": 18.7,
  "rpm": 1420,
  "measuredAt": "2026-04-28T09:15:30"
}
```

응답 예시:

```json
{
  "logId": 10521,
  "deviceStatus": "WARNING",
  "alertCreated": true,
  "alertId": 381
}
```

### `GET /dashboard/summary`

응답 예시:

```json
{
  "totalDevices": 12,
  "normalCount": 8,
  "warningCount": 3,
  "criticalCount": 1,
  "offlineCount": 0,
  "unacknowledgedAlerts": 4,
  "latestUpdatedAt": "2026-04-28T09:15:32",
  "devices": [
    {
      "deviceId": "7ef16c7d-0cf5-40cc-b320-4ed32d09a001",
      "name": "Press Machine 01",
      "status": "WARNING",
      "temperature": 73.4,
      "vibration": 2.31,
      "currentAmp": 18.7,
      "rpm": 1420
    }
  ]
}
```

### `GET /sensor-logs`

쿼리 파라미터:

| 이름 | 예시 | 설명 |
|---|---|---|
| deviceId | `7ef16c7d-...` | 장비 ID |
| from | `2026-04-28T00:00:00` | 시작 시각 |
| to | `2026-04-28T23:59:59` | 종료 시각 |
| page | `1` | 페이지 번호 |
| pageSize | `50` | 페이지 크기 |

응답 예시:

```json
{
  "page": 1,
  "pageSize": 50,
  "totalCount": 240,
  "items": [
    {
      "id": 10521,
      "deviceId": "7ef16c7d-0cf5-40cc-b320-4ed32d09a001",
      "temperature": 73.4,
      "vibration": 2.31,
      "currentAmp": 18.7,
      "rpm": 1420,
      "status": "WARNING",
      "measuredAt": "2026-04-28T09:15:30"
    }
  ]
}
```

### `POST /alerts/{alert_id}/ack`

요청 예시:

```json
{
  "userId": "6bda12cc-cd4f-4528-87f0-81b92e2b0011"
}
```

응답 예시:

```json
{
  "alertId": 381,
  "isAcknowledged": true,
  "acknowledgedAt": "2026-04-28T09:20:10"
}
```

---

## 8. WPF 화면 설계

### 화면 구성

| 화면 | 목적 | 주요 UI 요소 |
|---|---|---|
| 대시보드 | 전체 설비 상태를 한눈에 확인 | 상태 요약 카드, 설비 상태 그리드, 최근 알람 패널, 실시간 갱신 표시 |
| 장비 상세 | 특정 설비의 센서 추이와 상태 확인 | 장비 정보, 온도/진동/전류 차트, 최근 로그, 알람 이력 |
| 로그 조회 | 운영자가 기간별 센서 이력을 검색 | 장비 선택, 기간 필터, 로그 테이블, CSV 내보내기 |
| 알람 관리 | 미확인 알람 확인 및 처리 | 알람 리스트, 심각도 필터, 확인 버튼, 알람 상세 |
| 설정 | 장비별 임계치와 API 서버 주소 설정 | 임계치 입력, 저장 버튼, 연결 테스트 |

### 1. 대시보드 화면

| 영역 | 설명 |
|---|---|
| 상단 요약 | 전체 장비 수, 정상, 주의, 위험, 오프라인, 미확인 알람 수 표시 |
| 설비 카드 그리드 | 장비명, 라인명, 현재 상태, 최신 온도/진동/전류 표시 |
| 우측 알람 패널 | 최근 발생한 WARNING/CRITICAL 알람 표시 |
| 하단 상태바 | API 연결 상태, 마지막 갱신 시각 표시 |

MVVM 구성:

| 파일 | 역할 |
|---|---|
| `DashboardView.xaml` | 대시보드 UI |
| `DashboardViewModel.cs` | 요약 데이터 로드, 주기적 갱신 타이머 |
| `DashboardSummaryDto.cs` | API 응답 모델 |
| `ApiClient.cs` | FastAPI 호출 공통 서비스 |

### 2. 장비 상세 화면

| 영역 | 설명 |
|---|---|
| 장비 헤더 | 장비명, 위치, 현재 상태, 마지막 수신 시각 |
| 차트 탭 | 온도, 진동, 전류, RPM 시계열 차트 |
| 최근 로그 | 최근 50개 센서 로그 테이블 |
| 알람 이력 | 해당 장비의 알람 목록 |

### 3. 로그 조회 화면

| 영역 | 설명 |
|---|---|
| 검색 조건 | 장비 콤보박스, 시작일, 종료일, 상태 필터 |
| 결과 테이블 | 센서 로그 목록 |
| 액션 | 조회, 새로고침, CSV 내보내기 |

### 4. 알람 관리 화면

| 영역 | 설명 |
|---|---|
| 필터 | 전체, 미확인, WARNING, CRITICAL |
| 알람 리스트 | 발생 시각, 장비명, 심각도, 메시지, 확인 상태 |
| 확인 처리 | 선택 알람 확인 버튼 |

### 5. 설정 화면

| 영역 | 설명 |
|---|---|
| API 설정 | 서버 URL, 연결 테스트 |
| 장비 임계치 | 온도/진동 주의 및 위험 기준 |
| 저장 | 설정 저장 후 API 반영 |

---

## 9. Redis 활용 방식

| Key | Type | 예시 | 용도 |
|---|---|---|---|
| `device:{device_id}:latest` | Hash | `temperature=73.4` | 장비별 최신 센서값 저장 |
| `dashboard:summary` | String JSON | `{ "totalDevices": 12 }` | 대시보드 요약 캐시 |
| `alerts:queue` | List | `alert_id=381` | 신규 알람 큐 |
| `device:{device_id}:status` | String | `WARNING` | 장비 상태 빠른 조회 |

### 처리 전략

1. 센서 로그 저장 시 PostgreSQL에 원본 데이터를 저장한다.
2. 같은 트랜잭션 흐름에서 Redis 최신값을 갱신한다.
3. 대시보드 조회 API는 Redis 최신값을 우선 사용한다.
4. Redis 장애 시 PostgreSQL의 최근 로그를 조회하는 fallback을 둔다.
5. 대시보드 요약 캐시는 3초 TTL을 적용해 과도한 DB 조회를 줄인다.

---

## 10. Docker 구성

### 컨테이너 구성

| 서비스 | 설명 | 포트 |
|---|---|---|
| backend | FastAPI API 서버 | `8000:8000` |
| postgres | PostgreSQL DB | `5432:5432` |
| redis | Redis 캐시 | `6379:6379` |
| edge-agent | 센서 데이터 시뮬레이터 | 내부 실행 |

WPF frontend는 Windows 네이티브 앱이므로 Docker 컨테이너로 실행하지 않는다. 대신 API 서버 URL을 설정 파일로 주입한다.

### `docker-compose.yml` 예시

```yaml
version: "3.9"

services:
  backend:
    build:
      context: ../backend
      dockerfile: Dockerfile
    container_name: edgepulse-backend
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql+psycopg://edgepulse:edgepulse@postgres:5432/edgepulse
      REDIS_URL: redis://redis:6379/0
    depends_on:
      - postgres
      - redis

  postgres:
    image: postgres:16
    container_name: edgepulse-postgres
    ports:
      - "5432:5432"
    environment:
      POSTGRES_DB: edgepulse
      POSTGRES_USER: edgepulse
      POSTGRES_PASSWORD: edgepulse
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./postgres/init.sql:/docker-entrypoint-initdb.d/init.sql

  redis:
    image: redis:7
    container_name: edgepulse-redis
    ports:
      - "6379:6379"

  edge-agent:
    build:
      context: ../edge-agent
      dockerfile: Dockerfile
    container_name: edgepulse-edge-agent
    environment:
      API_BASE_URL: http://backend:8000/api/v1
    depends_on:
      - backend

volumes:
  postgres_data:
```

---

## 11. CI/CD 구성

### GitHub Actions 목표

| 단계 | 내용 |
|---|---|
| build | WPF 프로젝트 빌드, FastAPI 의존성 설치 |
| test | 백엔드 단위 테스트 실행 |
| docker image push | backend Docker 이미지 빌드 후 registry push |
| deploy | AWS EC2 또는 ECS에 배포 |

### `.github/workflows/ci.yml` 예시

```yaml
name: CI

on:
  push:
    branches: [ "main" ]
  pull_request:
    branches: [ "main" ]

jobs:
  backend-test:
    runs-on: ubuntu-latest

    services:
      postgres:
        image: postgres:16
        env:
          POSTGRES_DB: edgepulse_test
          POSTGRES_USER: edgepulse
          POSTGRES_PASSWORD: edgepulse
        ports:
          - 5432:5432
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5

      redis:
        image: redis:7
        ports:
          - 6379:6379

    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Install backend dependencies
        working-directory: backend
        run: pip install -r requirements.txt

      - name: Run backend tests
        working-directory: backend
        run: pytest

  wpf-build:
    runs-on: windows-latest

    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-dotnet@v4
        with:
          dotnet-version: "8.0.x"

      - name: Restore WPF
        working-directory: frontend/EdgePulse.Monitor.Wpf
        run: dotnet restore

      - name: Build WPF
        working-directory: frontend/EdgePulse.Monitor.Wpf
        run: dotnet build --configuration Release --no-restore

  docker-build:
    runs-on: ubuntu-latest
    needs: backend-test

    steps:
      - uses: actions/checkout@v4

      - name: Build backend image
        run: docker build -t edgepulse-backend:latest ./backend
```

### AWS 배포 구조 제안

5일 프로젝트에서는 실제 운영형 Kubernetes보다 단순한 구성이 적합하다.

```text
GitHub Actions
   |
   v
Docker Image Build
   |
   v
AWS EC2
   |
   +-- Docker Compose
       +-- FastAPI Backend
       +-- PostgreSQL
       +-- Redis
```

면접 설명용 확장 구조:

```text
AWS ECS Fargate
 ├─ FastAPI Service
 ├─ ElastiCache Redis
 ├─ RDS PostgreSQL
 └─ CloudWatch Logs
```

---

## 12. 5일 개발 일정표

| Day | 목표 | 작업 내용 | 완료 기준 |
|---|---|---|---|
| Day 1 | 프로젝트 골격 구성 | Git repo, Docker Compose, PostgreSQL/Redis, FastAPI 기본 구조, WPF MVVM 프로젝트 생성 | `docker compose up`으로 backend/postgres/redis 실행 |
| Day 2 | 데이터 수집 API 구현 | DB 모델, devices/sensor_logs API, Edge Agent 센서 시뮬레이터 구현 | Edge Agent가 2초마다 센서 로그 전송 |
| Day 3 | 대시보드 API와 Redis 구현 | dashboard summary API, Redis 최신값 캐시, 알람 생성 로직 구현 | Swagger에서 요약/알람 데이터 확인 |
| Day 4 | WPF 대시보드 구현 | API Client, DashboardView, 장비 카드, 차트, 알람 패널 구현 | WPF에서 실시간 상태 갱신 확인 |
| Day 5 | 마무리와 포트폴리오 정리 | 로그 조회, 설정 화면 최소 구현, GitHub Actions, README, 시연 스크립트 작성 | 로컬 시연 가능, 면접 설명 자료 완성 |

### 5일 범위 조절 기준

| 우선순위 | 반드시 구현 | 시간이 남으면 구현 |
|---|---|---|
| 1 | 센서 데이터 수집 API | WebSocket 실시간 push |
| 2 | WPF 대시보드 | gRPC Edge Agent |
| 3 | PostgreSQL 저장 | 사용자 로그인 |
| 4 | Redis 최신값 캐시 | AWS 실제 배포 |
| 5 | 알람 생성 | 이상 탐지 모델 |

---

## 13. 포트폴리오 어필 포인트

### 면접에서 설명할 핵심 문장

> 제조 설비 관제 PoC를 가정하고, Edge Agent가 센서 데이터를 수집해 FastAPI 서버로 전송하며, WPF 운영 대시보드에서 장비 상태와 알람을 실시간으로 확인하는 시스템을 구현했습니다. PostgreSQL에는 이력 데이터를 저장하고 Redis에는 최신 센서값과 대시보드 요약을 캐싱해 조회 성능과 구조적 분리를 고려했습니다.

### 기술 어필 포인트

| 어필 포인트 | 설명 방식 |
|---|---|
| Edge-Cloud 구조 직접 구현 | Edge Agent와 Cloud API 서버를 분리해 현장 데이터 수집 구조를 재현 |
| WPF + MVVM | ViewModel 중심으로 API 데이터 바인딩과 주기적 갱신 구현 |
| FastAPI 백엔드 | Swagger 기반 API 문서와 Pydantic 검증으로 빠른 API 개발 |
| PostgreSQL 설계 | 장비, 센서 로그, 알람, 설정 테이블로 운영 데이터 모델링 |
| Redis 적용 | 최신 센서값 캐시와 알람 큐를 통해 실시간 대시보드 성능 개선 |
| Docker 환경 | API, DB, Redis, Edge Agent를 docker-compose로 재현 가능하게 구성 |
| 시스템 안정성 | 알람 임계치, 오프라인 판단, Redis fallback, 헬스체크 설계 |
| CI/CD 경험 | GitHub Actions로 테스트와 빌드 자동화 구성 |

### 시연 시나리오

1. `docker compose up`으로 백엔드, DB, Redis, Edge Agent 실행
2. Swagger UI에서 `/sensor-logs`, `/dashboard/summary` 확인
3. WPF 앱 실행
4. 대시보드에서 장비 상태가 주기적으로 갱신되는 모습 시연
5. Edge Agent에서 위험 센서값을 발생시켜 알람 생성 확인
6. 알람 화면에서 알람 확인 처리
7. 로그 화면에서 특정 장비의 센서 이력 조회

### 예상 면접 질문과 답변 방향

| 질문 | 답변 방향 |
|---|---|
| 왜 WPF를 사용했나요? | 제조 현장 운영자는 Windows PC 기반 관제 도구를 사용하는 경우가 많고, 네이티브 UI와 장비 연동에 적합하기 때문 |
| 왜 FastAPI를 선택했나요? | Python 기반 센서 처리와 Edge AI 확장 가능성이 높고, 5일 PoC에서 API 구현 속도와 문서화 장점이 크기 때문 |
| Redis를 왜 썼나요? | 대시보드는 최신 상태 조회가 빈번하므로 매번 sensor_logs를 조회하지 않고 최신값을 캐싱하기 위해 사용 |
| PostgreSQL에는 무엇을 저장했나요? | 장비 마스터, 센서 이력, 알람, 임계치 설정처럼 영속성과 관계가 필요한 데이터를 저장 |
| 시스템 안정성은 어떻게 고려했나요? | 오프라인 판단, 알람 임계치, Redis 장애 시 DB fallback, API health check로 기본 안정성을 설계 |

---

## 14. 확장 아이디어

| 확장 아이디어 | 설명 |
|---|---|
| WebSocket 실시간 push | WPF 클라이언트가 polling 대신 WebSocket으로 실시간 상태 수신 |
| gRPC Edge Agent | Edge Agent와 서버 간 통신을 gRPC로 변경해 typed contract와 streaming 구조 적용 |
| Edge AI 이상 탐지 | Python 모델로 진동/온도 이상 패턴을 감지하고 알람 정확도 개선 |
| AWS 운영 배포 | RDS PostgreSQL, ElastiCache Redis, ECS Fargate, CloudWatch로 운영형 구조 확장 |
| 사용자 인증/권한 | 관리자와 운영자 권한 분리, 알람 확인 이력 추적 |
| 설비별 리포트 | 일별 가동률, 알람 발생 빈도, 평균 온도/진동 리포트 생성 |
| PLC/Modbus 연동 | 실제 산업 장비 프로토콜 연동 구조로 확장 |
| Prometheus/Grafana | API 서버 메트릭과 인프라 모니터링 추가 |

---

## 실행 목표

최소 완성 버전의 목표는 다음과 같다.

```text
Edge Agent
  -> FastAPI sensor ingest API
  -> PostgreSQL log 저장
  -> Redis latest cache
  -> WPF dashboard 조회 및 시각화
```

이 범위만 완성해도 채용공고의 핵심 키워드인 **WPF, FastAPI, Docker, PostgreSQL, Redis, Edge-Cloud, 운영 대시보드, 데이터 시각화, IoT 센서 데이터, PoC**를 면접에서 일관된 스토리로 설명할 수 있다.
