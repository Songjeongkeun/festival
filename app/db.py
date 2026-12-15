"""SQLite 저장소 계층: 연결, 테이블 생성, 쓰기 트랜잭션 헬퍼."""
import os
import sqlite3
from contextlib import contextmanager

DEFAULT_DB_PATH = "/app/data/app.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    event_date TEXT NOT NULL,
    location TEXT NOT NULL,
    capacity INTEGER NOT NULL CHECK (capacity BETWEEN 1 AND 100),
    description TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS registrations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_id INTEGER NOT NULL REFERENCES events(id),
    name TEXT NOT NULL,
    password_hash TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('confirmed', 'waitlisted')),
    created_at TEXT NOT NULL,
    UNIQUE (event_id, name)
);

CREATE INDEX IF NOT EXISTS idx_registrations_event_status
    ON registrations (event_id, status, created_at, id);
CREATE INDEX IF NOT EXISTS idx_events_date ON events (event_date, id);
"""


def get_db_path() -> str:
    # 테스트에서는 임시 경로를 쓸 수 있도록 호출할 때마다 환경 변수를 읽는다.
    return os.environ.get("DB_PATH", DEFAULT_DB_PATH)


def connect() -> sqlite3.Connection:
    path = get_db_path()
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    conn = sqlite3.connect(path, timeout=10, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    conn = connect()
    try:
        conn.executescript(SCHEMA)
    finally:
        conn.close()


@contextmanager
def read_conn():
    conn = connect()
    try:
        yield conn
    finally:
        conn.close()


@contextmanager
def write_tx():
    """BEGIN IMMEDIATE 쓰기 트랜잭션. 예외가 나면 롤백해서 아무것도 바뀌지 않는다."""
    conn = connect()
    try:
        conn.execute("BEGIN IMMEDIATE")
        try:
            yield conn
        except BaseException:
            conn.execute("ROLLBACK")
            raise
        else:
            conn.execute("COMMIT")
    finally:
        conn.close()
