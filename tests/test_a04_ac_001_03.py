from datetime import timedelta

from app.events import DATE_MSG, today_kst


def test_AC_001_03_create_event_rejects_past_date(client, create_event):
    today = today_kst()
    yesterday = (today - timedelta(days=1)).isoformat()

    for past_date in (yesterday, "2020-01-01"):
        res = create_event(event_date=past_date)
        assert res.status_code == 422
        body = res.json()
        assert body["field_errors"]["event_date"] == DATE_MSG

    assert client.get("/api/events").json()["events"] == []

    today_res = create_event(event_date=today.isoformat())
    assert today_res.status_code == 201
    events = client.get("/api/events").json()["events"]
    assert len(events) == 1
    assert events[0]["event_date"] == today.isoformat()
