from datetime import date, timedelta

from tests.conftest import future


def test_AC_001_01_created_event_appears_in_list(client, create_event):
    r = create_event(name="등산 모임", location="북한산", capacity=10)
    assert r.status_code == 201
    body = r.json()
    assert body["confirmed_count"] == 0 and body["waitlist_count"] == 0
    events = client.get("/api/events").json()["events"]
    assert [e["id"] for e in events] == [body["id"]]
    assert events[0]["name"] == "등산 모임"
    assert events[0]["location"] == "북한산"
    assert events[0]["capacity"] == 10


def test_AC_001_02_capacity_out_of_range_rejected(client, create_event):
    for bad in (0, 101, -1, 2.5, "abc", None):
        r = create_event(capacity=bad)
        assert r.status_code == 422, bad
        assert r.json()["field_errors"]["capacity"] == "정원은 1명부터 100명까지 입력해 주세요"
    assert client.get("/api/events").json()["events"] == []
    assert create_event(capacity=1).status_code == 201
    assert create_event(capacity=100).status_code == 201


def test_AC_001_03_past_date_rejected(client, create_event):
    r = create_event(event_date=future(-2))
    assert r.status_code == 422
    assert r.json()["field_errors"]["event_date"] == "오늘 이후 날짜를 골라 주세요"
    r = create_event(event_date="not-a-date")
    assert r.status_code == 422
    assert "event_date" in r.json()["field_errors"]
    assert client.get("/api/events").json()["events"] == []


def test_AC_001_input_errors(client, create_event):
    r = create_event(name="   ", location="x" * 31, description="d" * 201)
    assert r.status_code == 422
    errs = r.json()["field_errors"]
    assert set(errs) == {"name", "location", "description"}


def test_AC_002_01_list_sorted_by_date(client, create_event, register):
    far = create_event(name="먼 행사", event_date=future(30)).json()["id"]
    near = create_event(name="가까운 행사", event_date=future(3)).json()["id"]
    mid = create_event(name="중간 행사", event_date=future(10)).json()["id"]
    register(near, "김하나")
    events = client.get("/api/events").json()["events"]
    assert [e["id"] for e in events] == [near, mid, far]
    first = events[0]
    for key in ("name", "event_date", "location", "capacity", "confirmed_count", "waitlist_count"):
        assert key in first
    assert first["confirmed_count"] == 1


def test_AC_002_02_past_events_hidden(client, create_event, insert_event_directly):
    insert_event_directly("지난 행사", (date.today() - timedelta(days=3)).isoformat())
    upcoming = create_event(name="다가올 행사").json()["id"]
    events = client.get("/api/events").json()["events"]
    assert [e["id"] for e in events] == [upcoming]


def test_AC_002_03_detail_splits_confirmed_and_waitlist_in_order(client, create_event, register):
    eid = create_event(capacity=2).json()["id"]
    for name in ["가", "나", "다", "라"]:
        register(eid, name)
    d = client.get(f"/api/events/{eid}").json()
    assert [x["name"] for x in d["confirmed"]] == ["가", "나"]
    assert [x["order"] for x in d["confirmed"]] == [1, 2]
    assert [x["name"] for x in d["waitlist"]] == ["다", "라"]
    assert [x["position"] for x in d["waitlist"]] == [1, 2]
    assert d["remaining_seats"] == 0
    assert d["confirmed_count"] == 2 and d["waitlist_count"] == 2
    assert "password" not in str(d)


def test_AC_002_03_detail_404(client):
    r = client.get("/api/events/9999")
    assert r.status_code == 404
    assert r.json()["detail"] == "행사를 찾을 수 없습니다"


def test_AC_002_04_empty_list(client):
    r = client.get("/api/events")
    assert r.status_code == 200
    assert r.json() == {"events": []}
