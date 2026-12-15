"""FastAPI 앱: API, 헬스 체크, React 정적 화면 서빙."""
import os
import sqlite3
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse

from .db import init_db
from .events import router as events_router
from .registrations import router as registrations_router

DEFAULT_DIST = Path(__file__).resolve().parent.parent / "frontend" / "dist"

FALLBACK_HTML = """<!doctype html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<link rel="icon" href="data:," />
<title>사내 행사 참가 신청</title>
</head>
<body>
<div id="root">화면이 아직 빌드되지 않았습니다. frontend 폴더에서 npm run build를 실행해 주세요.</div>
</body>
</html>
"""


def dist_dir() -> Path:
    return Path(os.environ.get("FRONTEND_DIST", str(DEFAULT_DIST)))


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    print("서버 접속 주소: http://localhost:8000", flush=True)
    yield


app = FastAPI(title="사내 행사 참가 신청", lifespan=lifespan)
app.include_router(events_router)
app.include_router(registrations_router)


@app.exception_handler(sqlite3.Error)
async def sqlite_error_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={"detail": "서버 오류가 발생했습니다. 잠시 후 다시 시도해 주세요"},
    )


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/version")
def version():
    return {"sha": os.environ.get("GIT_SHA")}


@app.get("/", include_in_schema=False)
def index():
    index_file = dist_dir() / "index.html"
    if index_file.is_file():
        return FileResponse(index_file)
    return HTMLResponse(FALLBACK_HTML)


@app.get("/{path:path}", include_in_schema=False)
def static_files(path: str):
    """React 빌드 산출물(JS, CSS 등)을 각자의 주소로 제공한다."""
    if path.startswith("api/"):
        raise HTTPException(status_code=404, detail="찾을 수 없습니다")
    root = dist_dir().resolve()
    target = (root / path).resolve()
    if root in target.parents and target.is_file():
        return FileResponse(target)
    raise HTTPException(status_code=404, detail="찾을 수 없습니다")
