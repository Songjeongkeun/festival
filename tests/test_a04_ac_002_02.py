from datetime import timedelta

from app.events import today_kst


def test_AC_002_02_list_events_excludes_past_events(
    client, create_event, insert_event_directly
):
    today = today_kst()
    yesterday_id = insert_event_directly(
        "어제 지난 행사", (today - timedelta(days=1)).isoformat()
    )
    old_id = insert_event_directly(
        "일주일 전 행사", (today - timedelta(days=7)).isoformat()
    )

    today_res = create_event(name="오늘 행사", event_date=today.isoformat())
    assert today_res.status_code == 201
    today_id = today_res.json()["id"]

    future_res = create_event(
        name="다가올 행사", event_date=(today + timedelta(days=5)).isoformat()
    )
    assert future_res.status_code == 201
    future_id = future_res.json()["id"]

    response = client.get("/api/events")
    assert response.status_code == 200

    events = response.json()["events"]
    returned_ids = [event["id"] for event in events]
    returned_names = [event["name"] for event in events]

    assert yesterday_id not in returned_ids
    assert old_id not in returned_ids
    assert "어제 지난 행사" not in returned_names
    assert "일주일 전 행사" not in returned_names
    assert returned_ids == [today_id, future_id]
    assert returned_names == ["오늘 행사", "다가올 행사"]
