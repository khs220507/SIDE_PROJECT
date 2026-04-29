# Docker Commands

EdgePulse Monitor 개발 중 자주 쓰는 Docker / Docker Compose 명령어 정리 문서입니다.

이 프로젝트의 Compose 파일은 `infra/docker-compose.yml`에 있습니다. 아래 명령어는 기본적으로 저장소 루트에서 실행하는 방식을 기준으로 작성했습니다.

```powershell
docker compose -f infra/docker-compose.yml <command>
```

`infra` 폴더로 이동해서 실행해도 됩니다.

```powershell
cd infra
docker compose <command>
```

## 서비스 구성

| 서비스 | 컨테이너 이름 | 설명 | 포트 |
|---|---|---|---|
| `backend` | `edgepulse-backend` | FastAPI API 서버 | `8000:8000` |
| `postgres` | `edgepulse-postgres` | PostgreSQL DB | `5432:5432` |
| `redis` | `edgepulse-redis` | Redis 캐시 | `6379:6379` |
| `edge-agent` | `edgepulse-edge-agent` | 센서 데이터 전송 에이전트 | 내부 통신 |

## 전체 실행

백그라운드에서 전체 서비스를 실행합니다.

```powershell
docker compose -f infra/docker-compose.yml up -d
```

처음 실행하거나 Dockerfile, requirements.txt가 바뀐 경우 이미지를 다시 빌드하면서 실행합니다.

```powershell
docker compose -f infra/docker-compose.yml up -d --build
```

현재 터미널에서 로그를 보면서 실행합니다.

```powershell
docker compose -f infra/docker-compose.yml up
```

## 전체 중지

컨테이너를 중지하고 제거합니다. DB 볼륨은 유지됩니다.

```powershell
docker compose -f infra/docker-compose.yml down
```

컨테이너, 네트워크, DB 볼륨까지 제거합니다. PostgreSQL 데이터가 초기화됩니다.

```powershell
docker compose -f infra/docker-compose.yml down -v
```

## 상태 확인

Compose 서비스 상태를 확인합니다.

```powershell
docker compose -f infra/docker-compose.yml ps
```

실행 중인 전체 컨테이너를 확인합니다.

```powershell
docker ps
```

중지된 컨테이너까지 모두 확인합니다.

```powershell
docker ps -a
```

## 로그 확인

전체 서비스 로그를 확인합니다.

```powershell
docker compose -f infra/docker-compose.yml logs
```

전체 서비스 로그를 실시간으로 따라갑니다.

```powershell
docker compose -f infra/docker-compose.yml logs -f
```

특정 서비스 로그만 확인합니다.

```powershell
docker compose -f infra/docker-compose.yml logs -f backend
docker compose -f infra/docker-compose.yml logs -f edge-agent
docker compose -f infra/docker-compose.yml logs -f postgres
docker compose -f infra/docker-compose.yml logs -f redis
```

최근 100줄만 확인합니다.

```powershell
docker compose -f infra/docker-compose.yml logs --tail 100 backend
```

## 특정 서비스 제어

특정 서비스만 시작합니다.

```powershell
docker compose -f infra/docker-compose.yml up -d postgres redis
docker compose -f infra/docker-compose.yml up -d backend
docker compose -f infra/docker-compose.yml up -d edge-agent
```

특정 서비스만 중지합니다.

```powershell
docker compose -f infra/docker-compose.yml stop edge-agent
```

중지된 서비스를 다시 시작합니다.

```powershell
docker compose -f infra/docker-compose.yml start edge-agent
```

서비스를 재시작합니다.

```powershell
docker compose -f infra/docker-compose.yml restart backend
```

## 이미지 빌드

전체 이미지를 빌드합니다.

```powershell
docker compose -f infra/docker-compose.yml build
```

특정 서비스 이미지만 빌드합니다.

```powershell
docker compose -f infra/docker-compose.yml build backend
docker compose -f infra/docker-compose.yml build edge-agent
```

캐시를 사용하지 않고 다시 빌드합니다.

```powershell
docker compose -f infra/docker-compose.yml build --no-cache backend
```

## 컨테이너 접속

backend 컨테이너에 셸로 접속합니다.

```powershell
docker compose -f infra/docker-compose.yml exec backend sh
```

edge-agent 컨테이너에 셸로 접속합니다.

```powershell
docker compose -f infra/docker-compose.yml exec edge-agent sh
```

PostgreSQL에 접속합니다.

```powershell
docker compose -f infra/docker-compose.yml exec postgres psql -U edgepulse -d edgepulse
```

Redis CLI에 접속합니다.

```powershell
docker compose -f infra/docker-compose.yml exec redis redis-cli
```

## API 확인

backend가 실행 중이면 FastAPI 문서를 브라우저에서 확인할 수 있습니다.

```text
http://localhost:8000/docs
```

PowerShell에서 health 또는 API 응답을 확인할 때는 다음처럼 호출합니다.

```powershell
Invoke-WebRequest http://localhost:8000/docs
```

## DB 초기화

PostgreSQL 데이터를 완전히 초기화하려면 볼륨을 제거한 뒤 다시 실행합니다.

```powershell
docker compose -f infra/docker-compose.yml down -v
docker compose -f infra/docker-compose.yml up -d --build
```

`infra/postgres/init.sql`은 PostgreSQL 컨테이너가 처음 초기화될 때 실행됩니다. 이미 생성된 볼륨이 있으면 `init.sql` 변경 사항이 자동으로 다시 적용되지 않습니다. 이 경우 `down -v`로 볼륨을 지운 뒤 다시 실행해야 합니다.

## 리소스 정리

사용하지 않는 컨테이너, 네트워크, 이미지 캐시를 정리합니다.

```powershell
docker system prune
```

사용하지 않는 볼륨까지 정리합니다. 다른 프로젝트의 Docker 볼륨도 삭제될 수 있으므로 주의해서 사용합니다.

```powershell
docker system prune --volumes
```

## 단일 Dockerfile 실행

Compose를 쓰지 않고 backend 이미지만 직접 빌드할 수 있습니다.

```powershell
docker build -t edgepulse-backend ./backend
```

backend 컨테이너를 직접 실행합니다. 이 방식은 PostgreSQL, Redis 연결 정보를 별도로 준비해야 하므로 일반 개발에서는 Compose 사용을 권장합니다.

```powershell
docker run --rm -p 8000:8000 edgepulse-backend
```

edge-agent 이미지를 직접 빌드합니다.

```powershell
docker build -t edgepulse-edge-agent ./edge-agent
```

## 자주 쓰는 흐름

처음 실행:

```powershell
docker compose -f infra/docker-compose.yml up -d --build
docker compose -f infra/docker-compose.yml ps
docker compose -f infra/docker-compose.yml logs -f backend
```

backend 코드 수정 후 재빌드:

```powershell
docker compose -f infra/docker-compose.yml up -d --build backend
docker compose -f infra/docker-compose.yml logs -f backend
```

edge-agent만 잠시 멈추기:

```powershell
docker compose -f infra/docker-compose.yml stop edge-agent
```

DB까지 깨끗하게 초기화:

```powershell
docker compose -f infra/docker-compose.yml down -v
docker compose -f infra/docker-compose.yml up -d --build
```

문제가 생겼을 때 기본 확인 순서:

```powershell
docker compose -f infra/docker-compose.yml ps
docker compose -f infra/docker-compose.yml logs --tail 100 backend
docker compose -f infra/docker-compose.yml logs --tail 100 postgres
docker compose -f infra/docker-compose.yml logs --tail 100 redis
```

## 오류 해결

### `the attribute version is obsolete`

Docker Compose v2에서는 `version` 속성을 더 이상 사용하지 않습니다. `infra/docker-compose.yml`의 최상단에 `version: "3.9"` 같은 줄이 있으면 제거합니다.

현재 Compose 파일은 `services:`로 바로 시작하면 됩니다.

```yaml
services:
  backend:
    build:
      context: ../backend
      dockerfile: Dockerfile
```

### `Docker Desktop is unable to start`

이 오류는 Compose 파일 문제가 아니라 Docker Desktop 엔진이 실행되지 않은 상태입니다.

확인 순서:

```powershell
docker version
docker info
```

`Server` 정보가 나오지 않거나 Docker Desktop 시작 오류가 나오면 다음을 확인합니다.

1. Windows에서 Docker Desktop을 직접 실행합니다.
2. Docker Desktop 좌하단 또는 상단 상태가 `Docker Engine running`인지 확인합니다.
3. Docker Desktop이 계속 시작되지 않으면 종료 후 다시 실행합니다.
4. WSL2 기반이면 PowerShell에서 WSL 상태를 확인합니다.

```powershell
wsl --status
wsl --list --verbose
```

Docker Desktop이 정상 실행된 뒤 다시 Compose를 실행합니다.

```powershell
docker compose -f infra/docker-compose.yml up -d --build
```
