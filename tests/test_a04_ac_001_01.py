from datetime import date, timedelta


def test_AC_001_01_create_event_appears_in_list(client):
    event_date = (date.today() + timedelta(days=7)).isoformat()
    payload = {
        "name": "사내 보드게임 모임",
        "event_date": event_date,
        "location": "본관 3층 라운지",
        "capacity": 12,
    }

    create_res = client.post("/api/events", json=payload)
    assert create_res.status_code == 201
    created = create_res.json()
    assert isinstance(created["id"], int)
    assert created["name"] == payload["name"]
    assert created["event_date"] == event_date
    assert created["location"] == payload["location"]
    assert created["capacity"] == payload["capacity"]
    assert created["confirmed_count"] == 0
    assert created["waitlist_count"] == 0

    list_res = client.get("/api/events")
    assert list_res.status_code == 200
    events = list_res.json()["events"]
    assert len(events) == 1
    item = events[0]
    assert item["id"] == created["id"]
    assert item["name"] == payload["name"]
    assert item["event_date"] == event_date
    assert item["location"] == payload["location"]
    assert item["capacity"] == payload["capacity"]
    assert item["confirmed_count"] == 0
    assert item["waitlist_count"] == 0
