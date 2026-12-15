def test_AC_003_01_register_confirmed_when_seats_available(client, create_event, register):
    event_resp = create_event(capacity=3)
    assert event_resp.status_code == 201
    event_id = event_resp.json()["id"]

    first = register(event_id, "김하나", "1234")
    assert first.status_code == 201
    assert first.json()["status"] == "confirmed"

    second = register(event_id, "이두리", "5678")
    assert second.status_code == 201
    body = second.json()
    assert body["name"] == "이두리"
    assert body["status"] == "confirmed"
    assert body["waitlist_position"] is None
    assert body["message"] == "참가 확정으로 신청되었습니다"

    detail = client.get(f"/api/events/{event_id}")
    assert detail.status_code == 200
    data = detail.json()
    assert data["confirmed_count"] == 2
    assert data["waitlist_count"] == 0
    assert data["remaining_seats"] == 1
    assert [(item["name"], item["order"]) for item in data["confirmed"]] == [
        ("김하나", 1),
        ("이두리", 2),
    ]
    assert data["waitlist"] == []
