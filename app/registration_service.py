"""참가 신청·취소·대기자 확정 트랜잭션."""
import hashlib
import hmac
import secrets
import sqlite3
from datetime import datetime, timezone

from .db import write_tx

PBKDF2_ITERATIONS = 100_000


class EventNotFound(Exception):
    pass


class DuplicateName(Exception):
    pass


class RegistrationNotFound(Exception):
    pass


class WrongPassword(Exception):
    pass


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS)
    return f"{salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        salt_hex, digest_hex = stored.split("$", 1)
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(digest_hex)
    except ValueError:
        return False
    actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS)
    return hmac.compare_digest(actual, expected)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def register(event_id: int, name: str, password: str) -> dict:
    """정원 확인과 저장을 한 트랜잭션으로 처리한다. 실패하면 롤백된다."""
    password_hash = hash_password(password)
    with write_tx() as conn:
        ev = conn.execute("SELECT id, capacity FROM events WHERE id = ?", (event_id,)).fetchone()
        if ev is None:
            raise EventNotFound()
        if conn.execute(
            "SELECT 1 FROM registrations WHERE event_id = ? AND name = ?", (event_id, name)
        ).fetchone():
            raise DuplicateName()
        confirmed = conn.execute(
            "SELECT COUNT(*) FROM registrations WHERE event_id = ? AND status = 'confirmed'",
            (event_id,),
        ).fetchone()[0]
        status = "confirmed" if confirmed < ev["capacity"] else "waitlisted"
        created_at = _now()
        try:
            cur = conn.execute(
                "INSERT INTO registrations (event_id, name, password_hash, status, created_at) "
                "VALUES (?, ?, ?, ?, ?)",
                (event_id, name, password_hash, status, created_at),
            )
        except sqlite3.IntegrityError:
            raise DuplicateName()
        reg_id = cur.lastrowid
        position = None
        if status == "waitlisted":
            position = conn.execute(
                "SELECT COUNT(*) FROM registrations WHERE event_id = ? AND status = 'waitlisted' "
                "AND (created_at < ? OR (created_at = ? AND id <= ?))",
                (event_id, created_at, created_at, reg_id),
            ).fetchone()[0]
    if status == "waitlisted":
        message = f"자리가 다 차서 대기 {position}번으로 신청되었습니다"
    else:
        message = "참가 확정으로 신청되었습니다"
    return {
        "id": reg_id,
        "name": name,
        "status": status,
        "waitlist_position": position,
        "message": message,
    }


def cancel(event_id: int, registration_id: int, password: str) -> dict:
    """비밀번호 확인, 삭제, 대기 1번 확정을 한 트랜잭션으로 처리한다."""
    with write_tx() as conn:
        reg = conn.execute(
            "SELECT id, status, password_hash FROM registrations WHERE id = ? AND event_id = ?",
            (registration_id, event_id),
        ).fetchone()
        if reg is None:
            raise RegistrationNotFound()
        if not verify_password(password, reg["password_hash"]):
            raise WrongPassword()
        conn.execute("DELETE FROM registrations WHERE id = ?", (registration_id,))
        promoted = None
        if reg["status"] == "confirmed":
            nxt = conn.execute(
                "SELECT id, name FROM registrations WHERE event_id = ? AND status = 'waitlisted' "
                "ORDER BY created_at ASC, id ASC LIMIT 1",
                (event_id,),
            ).fetchone()
            if nxt is not None:
                conn.execute("UPDATE registrations SET status = 'confirmed' WHERE id = ?", (nxt["id"],))
                promoted = {"id": nxt["id"], "name": nxt["name"]}
    return {
        "cancelled_id": registration_id,
        "cancelled_status": reg["status"],
        "promoted": promoted,
    }
