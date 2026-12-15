# 사내 행사 참가 신청

오르빗팀(김하나, 이두리)의 사내 동아리 행사 참가 신청 서비스입니다.
행사에 정원을 정해 참가 신청을 받고, 자리가 차면 대기자로 받았다가 취소가 생기면 대기 순서대로 자동으로 참가 확정합니다.

## 구현한 기능

| ID | 이름 |
| --- | --- |
| FEAT-001 | 행사 등록 |
| FEAT-002 | 행사 목록과 참가 현황 보기 |
| FEAT-003 | 참가 신청 |
| FEAT-004 | 신청 취소와 대기자 자동 확정 |

## 기술 스택

- 백엔드: Python, FastAPI
- 화면: React (Vite)
- 데이터베이스: SQLite

## 폴더 구조

```
Dockerfile              # 다단계 빌드(React 빌드 + FastAPI 서버)
requirements.txt        # Python 패키지(pytest 포함)
app/                    # FastAPI 서버
  main.py               # 앱, /health, /version, 정적 화면 서빙
  db.py                 # SQLite 연결·테이블·트랜잭션
  events.py             # 행사 등록/목록/상세 API
  registrations.py      # 신청/취소 API
  registration_service.py  # 신청·취소·대기자 확정 트랜잭션
frontend/               # React 화면 (src/pages, src/__tests__)
tests/                  # pytest 테스트
```

## 설치·실행

Docker로 실행:

```bash
docker build -t event-signup .
docker run --rm -p 8000:8000 -v "$(pwd)/data:/app/data" event-signup
```

Docker 없이 실행:

```bash
cd frontend && npm install && npm run build && cd ..
pip install -r requirements.txt
DB_PATH=./data/app.db python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

서버 접속 주소: http://localhost:8000

## 테스트 실행

```bash
pip install -r requirements.txt
python -m pytest
```

화면 테스트:

```bash
cd frontend
npm install
npm test
```

## 환경변수

| 이름 | 설명 |
| --- | --- |
| DB_PATH | SQLite 파일 경로 (기본 /app/data/app.db) |
| FRONTEND_DIST | React 빌드 산출물 폴더 (기본 frontend/dist) |
| GIT_SHA | GET /version 이 돌려주는 배포 식별자 |

## 아직 정해지지 않은 항목 (코드에 TODO(결정 필요)로 표시)

- '오늘' 기준 시간대: 기본 Asia/Seoul
- 지난 날짜 행사에 대한 신청·취소 허용 여부: 현재 제한 없음
- 취소 비밀번호 반복 실패 제한: 현재 없음
- 같은 이름·날짜·장소 행사 중복 등록: 막지 않음
