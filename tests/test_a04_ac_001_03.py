from datetime import timedelta

from app.events import today_kst


def test_AC_001_03_reject_past_event_date(client, create_event):
    today = today_kst()
    yesterday = (today - timedelta(days=1)).isoformat()
    past_date = (today - timedelta(days=30)).isoformat()

    for bad_date in (yesterday, past_date):
        res = create_event(name="지난 날짜 행사", event_date=bad_date)
        assert res.status_code == 422
        body = res.json()
        assert body["field_errors"]["event_date"] == "오늘 이후 날짜를 골라 주세요"

    list_res = client.get("/api/events")
    assert list_res.status_code == 200
    assert list_res.json()["events"] == []

    today_res = create_event(name="오늘 행사", event_date=today.isoformat())
    assert today_res.status_code == 201
    events = client.get("/api/events").json()["events"]
    assert len(events) == 1
    assert events[0]["event_date"] == today.isoformat()
