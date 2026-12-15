"""행사 등록·목록·상세 API."""
from datetime import date, datetime, timedelta, timezone
from typing import Any

from fastapi import APIRouter, Body, HTTPException
from fastapi.responses import JSONResponse

from .db import read_conn, write_tx

try:
    from zoneinfo import ZoneInfo

    KST = ZoneInfo("Asia/Seoul")
except Exception:  # tzdata가 없는 환경 대비
    KST = timezone(timedelta(hours=9))

router = APIRouter(prefix="/api/events")

CAPACITY_MSG = "정원은 1명부터 100명까지 입력해 주세요"
DATE_MSG = "오늘 이후 날짜를 골라 주세요"


def today_kst() -> date:
    # TODO(결정 필요): '오늘' 기준 시간대. 기본값은 Asia/Seoul.
    return datetime.now(KST).date()


def validation_response(field_errors: dict) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={"detail": "입력 오류", "field_errors": field_errors},
    )


def _validate_event(payload: Any):
    errors: dict = {}
    if not isinstance(payload, dict):
        payload = {}

    name = payload.get("name")
    if not isinstance(name, str) or not name.strip():
        errors["name"] = "행사 이름을 입력해 주세요 (1자 이상 30자 이하)"
    elif len(name.strip()) > 30:
        errors["name"] = "행사 이름은 30자 이하로 입력해 주세요"
    name = name.strip() if isinstance(name, str) else ""

    location = payload.get("location")
    if not isinstance(location, str) or not location.strip():
        errors["location"] = "장소를 입력해 주세요 (1자 이상 30자 이하)"
    elif len(location.strip()) > 30:
        errors["location"] = "장소는 30자 이하로 입력해 주세요"
    location = location.strip() if isinstance(location, str) else ""

    raw_date = payload.get("event_date")
    event_date = None
    if isinstance(raw_date, str) and raw_date.strip():
        try:
            event_date = date.fromisoformat(raw_date.strip())
        except ValueError:
            errors["event_date"] = DATE_MSG
        else:
            if event_date < today_kst():
                errors["event_date"] = DATE_MSG
    elif raw_date is None or (isinstance(raw_date, str) and not raw_date.strip()):
        errors["event_date"] = "날짜를 입력해 주세요"
    else:
        errors["event_date"] = DATE_MSG

    capacity = payload.get("capacity")
    if isinstance(capacity, bool) or not isinstance(capacity, int) or not 1 <= capacity <= 100:
        errors["capacity"] = CAPACITY_MSG

    description = payload.get("description")
    if description is None:
        description = ""
    elif not isinstance(description, str):
        errors["description"] = "설명은 글자로 입력해 주세요"
        description = ""
    elif len(description) > 200:
        errors["description"] = "설명은 200자 이하로 입력해 주세요"

    return errors, name, event_date, location, capacity, description


@router.post("", status_code=201)
def create_event(payload: Any = Body(default=None)):
    errors, name, event_date, location, capacity, description = _validate_event(payload)
    if errors:
        return validation_response(errors)
    created_at = datetime.now(timezone.utc).isoformat(timespec="microseconds")
    with write_tx() as conn:
        cur = conn.execute(
            "INSERT INTO events (name, event_date, location, capacity, description, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (name, event_date.isoformat(), location, capacity, description, created_at),
        )
        event_id = cur.lastrowid
    return {
        "id": event_id,
        "name": name,
        "event_date": event_date.isoformat(),
        "location": location,
        "capacity": capacity,
        "description": description,
        "confirmed_count": 0,
        "waitlist_count": 0,
    }


@router.get("")
def list_events():
    today = today_kst().isoformat()
    with read_conn() as conn:
        rows = conn.execute(
            """
            SELECT e.id, e.name, e.event_date, e.location, e.capacity,
                (SELECT COUNT(*) FROM registrations r
                  WHERE r.event_id = e.id AND r.status = 'confirmed') AS confirmed_count,
                (SELECT COUNT(*) FROM registrations r
                  WHERE r.event_id = e.id AND r.status = 'waitlisted') AS waitlist_count
            FROM events e
            WHERE e.event_date >= ?
            ORDER BY e.event_date ASC, e.id ASC
            """,
            (today,),
        ).fetchall()
    return {"events": [dict(r) for r in rows]}


@router.get("/{event_id}")
def get_event(event_id: int):
    with read_conn() as conn:
        ev = conn.execute(
            "SELECT id, name, event_date, location, capacity, description FROM events WHERE id = ?",
            (event_id,),
        ).fetchone()
        if ev is None:
            raise HTTPException(status_code=404, detail="행사를 찾을 수 없습니다")
        regs = conn.execute(
            "SELECT id, name, status FROM registrations WHERE event_id = ? "
            "ORDER BY created_at ASC, id ASC",
            (event_id,),
        ).fetchall()
    confirmed = [
        {"id": r["id"], "name": r["name"], "order": i}
        for i, r in enumerate([r for r in regs if r["status"] == "confirmed"], start=1)
    ]
    waitlist = [
        {"id": r["id"], "name": r["name"], "position": i}
        for i, r in enumerate([r for r in regs if r["status"] == "waitlisted"], start=1)
    ]
    return {
        "event": dict(ev),
        "confirmed_count": len(confirmed),
        "waitlist_count": len(waitlist),
        "remaining_seats": ev["capacity"] - len(confirmed),
        "confirmed": confirmed,
        "waitlist": waitlist,
    }
