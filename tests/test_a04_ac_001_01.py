from tests.conftest import future


def test_AC_001_01_create_event_appears_in_list(client):
    payload = {
        "name": "사내 풋살 모임",
        "event_date": future(7),
        "location": "본관 옥상 풋살장",
        "capacity": 12,
    }

    create_res = client.post("/api/events", json=payload)
    assert create_res.status_code == 201
    created = create_res.json()
    assert created["name"] == payload["name"]
    assert created["event_date"] == payload["event_date"]
    assert created["location"] == payload["location"]
    assert created["capacity"] == payload["capacity"]
    assert created["confirmed_count"] == 0
    assert created["waitlist_count"] == 0

    list_res = client.get("/api/events")
    assert list_res.status_code == 200
    events = list_res.json()["events"]
    matched = [ev for ev in events if ev["id"] == created["id"]]
    assert len(matched) == 1
    assert matched[0]["name"] == payload["name"]
    assert matched[0]["event_date"] == payload["event_date"]
    assert matched[0]["location"] == payload["location"]
    assert matched[0]["capacity"] == payload["capacity"]
    assert matched[0]["confirmed_count"] == 0
    assert matched[0]["waitlist_count"] == 0
