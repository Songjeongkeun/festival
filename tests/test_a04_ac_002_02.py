from datetime import timedelta

from app.events import today_kst


def test_AC_002_02_exclude_past_events_from_list(
    client, create_event, insert_event_directly
):
    today = today_kst()
    yesterday = (today - timedelta(days=1)).isoformat()
    last_month = (today - timedelta(days=30)).isoformat()
    today_str = today.isoformat()
    next_week = (today + timedelta(days=7)).isoformat()

    past_old_id = insert_event_directly("지난달 행사", last_month)
    past_yesterday_id = insert_event_directly("어제 행사", yesterday)

    today_res = create_event(name="오늘 행사", event_date=today_str)
    assert today_res.status_code == 201
    today_id = today_res.json()["id"]

    future_res = create_event(name="다음주 행사", event_date=next_week)
    assert future_res.status_code == 201
    future_id = future_res.json()["id"]

    resp = client.get("/api/events")
    assert resp.status_code == 200

    events = resp.json()["events"]
    returned_ids = [ev["id"] for ev in events]
    returned_names = [ev["name"] for ev in events]

    assert past_old_id not in returned_ids
    assert past_yesterday_id not in returned_ids
    assert returned_ids == [today_id, future_id]
    assert returned_names == ["오늘 행사", "다음주 행사"]
