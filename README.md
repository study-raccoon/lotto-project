# 6/45 Lotto 웹 서비스

Django + Docker로 구성된 로또 웹 서비스입니다.

## 기술 스택

| 구성 요소 | 기술 |
|-----------|------|
| 백엔드 | Django 4.2 |
| 데이터베이스 | PostgreSQL 15 |
| 웹 서버 | Nginx 1.25 |
| WSGI | Gunicorn |
| 컨테이너 | Docker + Docker Compose |

## 서비스 구조

```
[Client]
   ↓ HTTP :80
[Nginx]  ← /static/ (정적 파일)
   ↓ proxy_pass
[Gunicorn + Django]
   ↓ psycopg2
[PostgreSQL]
```

## 기능

### 사용자
- 홈 화면: 6/45 Lotto 배너, 메뉴 진입
- 복권 구매
  - 수동 번호: 1~45 중 6개 직접 선택
  - 자동 번호: 랜덤 6개 자동 선택
- 당첨 확인: 티켓 ID 입력으로 당첨 여부 확인

### 관리자 (`/admin-panel/`)
- 대시보드: 전체 통계 및 최근 추첨 현황
- 판매 내역: 전체 티켓 조회
- 추첨 관리: 자동/수동 추첨
- 당첨 내역: 회차별 당첨자 조회

## 빠른 시작

### 1. 환경 변수 설정
```bash
cp .env.example .env
# .env 파일 편집 (SECRET_KEY 변경 필수)
```

### 2. 실행
```bash
docker compose up -d --build
```

### 3. 접속
- 사용자: http://localhost
- 관리자: http://localhost/admin-panel/login/
  - 기본 ID: `admin` / PW: `admin1234`

### 4. 종료
```bash
docker compose down
```

### 데이터까지 삭제
```bash
docker compose down -v
```

## 컨테이너 구성

| 컨테이너 | 역할 |
|----------|------|
| `lotto_db` | PostgreSQL 데이터베이스 |
| `lotto_web` | Django + Gunicorn 앱 서버 |
| `lotto_nginx` | Nginx 리버스 프록시 |

## 유용한 명령어

```bash
# 로그 확인
docker compose logs -f web

# Django 쉘
docker compose exec web python manage.py shell

# 마이그레이션 수동 실행
docker compose exec web python manage.py migrate

# 컨테이너 상태 확인
docker compose ps
```

## 당첨 기준

| 등수 | 조건 |
|------|------|
| 1등 | 6개 일치 |
| 2등 | 5개 + 보너스 번호 일치 |
| 3등 | 5개 일치 |
| 4등 | 4개 일치 |
| 5등 | 3개 일치 |
