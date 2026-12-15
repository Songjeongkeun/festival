import sqlite3
from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient


def future(days: int = 7) -> str:
    return (date.today() + timedelta(days=days)).isoformat()


@pytest.fixture
def db_path(tmp_path, monkeypatch):
    path = tmp_path / "test.db"
    monkeypatch.setenv("DB_PATH", str(path))
    return str(path)


@pytest.fixture
def client(db_path):
    from app.main import app

    with TestClient(app) as c:
        yield c


@pytest.fixture
def create_event(client):
    def _create(**overrides):
        body = {
            "name": "볼링 모임",
            "event_date": future(7),
            "location": "본관 3층",
            "capacity": 2,
            "description": "함께 볼링을 쳐요",
        }
        body.update(overrides)
        return client.post("/api/events", json=body)

    return _create


@pytest.fixture
def register(client):
    def _register(event_id, name, password="1234"):
        return client.post(
            f"/api/events/{event_id}/registrations", json={"name": name, "password": password}
        )

    return _register


@pytest.fixture
def cancel(client):
    def _cancel(event_id, reg_id, password="1234"):
        return client.post(
            f"/api/events/{event_id}/registrations/{reg_id}/cancel", json={"password": password}
        )

    return _cancel


@pytest.fixture
def insert_event_directly(client, db_path):
    """날짜 검증을 거치지 않고 DB에 바로 행사를 넣는다(지난 행사 테스트용)."""

    def _insert(name, event_date, capacity=5):
        conn = sqlite3.connect(db_path)
        cur = conn.execute(
            "INSERT INTO events (name, event_date, location, capacity, description, created_at) "
            "VALUES (?, ?, '장소', ?, '', '2020-01-01T00:00:00')",
            (name, event_date, capacity),
        )
        conn.commit()
        event_id = cur.lastrowid
        conn.close()
        return event_id

    return _insert
